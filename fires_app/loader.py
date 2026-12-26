# -*- coding: utf-8 -*-

import logging
import os
import tempfile
import urllib.request
import zipfile
from datetime import datetime
from decimal import Decimal

from django.contrib.gis.gdal import DataSource, OGRGeometry
from django.contrib.gis.geos import GEOSGeometry
from django.db import transaction

from fires_app.models import FireModis, FireViirs, Satellite


class DBLoader:
    LOGGER_NAME = 'update.abstract.dbloader'
    model = None

    def __init__(self):
        self.logger = logging.getLogger(self.LOGGER_NAME)
        self.logger.setLevel(logging.INFO)
        self._satellites = {}

    def get_satellite(self, short_name):
        name = str(short_name)
        if name not in self._satellites:
            self._satellites[name] = Satellite.objects.get(short_satellite_name=name)
        return self._satellites[name]

    def parse_feature(self, feature, geom):
        raise NotImplementedError

    def upsert_feature(self, feature, filter_geometry=None):
        geom = feature.geom.geos
        if filter_geometry and not geom.intersects(filter_geometry):
            return None, False

        data = self.parse_feature(feature, geom)
        existing = self.model.objects.filter(
            geometry=data['geometry'],
            date=data['date'],
        ).first()

        if existing is None:
            return self.model.objects.create(**data), True

        if existing.confidence < data['confidence']:
            old_conf = existing.confidence
            for field, value in data.items():
                setattr(existing, field, value)
            existing.save()
            self.logger.info(
                '%s confidence updated: %s (%s -> %s)',
                self.model.__name__,
                existing.id,
                old_conf,
                data['confidence'],
            )
            return existing, True

        return existing, False

    @transaction.atomic
    def update_features(self, features, filter_geometry=None):
        self.logger.info('Update features...')
        updated = 0

        for feat in features:
            if feat.geom.geom_type != 'Point':
                self.logger.warning('Invalid geometry type: %s', feat.geom.wkt)
                continue
            try:
                _, changed = self.upsert_feature(feat, filter_geometry=filter_geometry)
            except (TypeError, ValueError) as e:
                self.logger.warning('Feature data error: %s', e)
                continue
            except Exception as e:
                self.logger.warning('Feature error: %s', e)
                continue

            if changed:
                updated += 1

        self.logger.info('Ok. Updated %s features.', updated)
        return updated

    def update(self, url, filter_geometry=None):
        if filter_geometry:
            if isinstance(filter_geometry, str):
                filter_geometry = GEOSGeometry(filter_geometry)
            elif isinstance(filter_geometry, OGRGeometry):
                filter_geometry = filter_geometry.geos
            else:
                raise TypeError('invalid filter_geometry type')

        self.logger.info('Start downloading %s ...', url)
        req = urllib.request.Request(
            url,
            headers={
                'Cache-Control': 'no-cache',
                'Pragma': 'no-cache',
                'User-Agent': 'Mozilla/5.0',
            },
        )

        with tempfile.TemporaryDirectory(prefix='firms_') as tmpdir:
            zip_path = os.path.join(tmpdir, 'archive.zip')
            with urllib.request.urlopen(req, timeout=60) as resp, open(zip_path, 'wb') as out:
                out.write(resp.read())

            with zipfile.ZipFile(zip_path, 'r') as zf:
                zf.extractall(tmpdir)

            shp_files = [
                os.path.join(root, name)
                for root, _, files in os.walk(tmpdir)
                for name in files
                if name.lower().endswith('.shp')
            ]
            if not shp_files:
                raise FileNotFoundError(f'No .shp file found in archive from {url}')

            ds = DataSource(shp_files[0])
            try:
                layer = ds[0]
                self.logger.info('Download done: %s features', len(layer))
                return self.update_features(layer, filter_geometry)
            finally:
                ds = None


class ModisDBLoader(DBLoader):
    LOGGER_NAME = 'update.modis.dbloader'
    model = FireModis

    def parse_feature(self, feature, geom):
        acq_time = str(feature['ACQ_TIME']).zfill(4)
        acq_datetime = f"{feature['ACQ_DATE']}{acq_time}"
        date = datetime.strptime(acq_datetime, '%Y-%m-%d%H%M')

        return {
            'date': date,
            'cdate': date.strftime('%Y-%m-%d'),
            'ctime': date.strftime('%H:%M:%S'),
            'satellite': self.get_satellite(feature['SATELLITE']),
            'confidence': Decimal(str(feature['CONFIDENCE'])),
            'frp': Decimal(str(feature['FRP'])),
            'brightness21': Decimal(str(feature['BRIGHTNESS'])),
            'brightness31': Decimal(str(feature['BRIGHT_T31'])),
            'scan': Decimal(str(feature['SCAN'])),
            'track': Decimal(str(feature['TRACK'])),
            'version': str(feature['VERSION']),
            'night': feature['DAYNIGHT'] == 'N',
            'geometry': geom,
        }


class ViirsDBLoader(DBLoader):
    LOGGER_NAME = 'update.viirs.dbloader'
    model = FireViirs

    CONFIDENCE_MAP = {
        'l': 0,
        'low': 0,
        'n': 50,
        'nominal': 50,
        'h': 100,
        'high': 100,
    }

    def get_confidence(self, confidence):
        key = str(confidence).strip().lower()
        return self.CONFIDENCE_MAP.get(key, 0)

    def parse_feature(self, feature, geom):
        acq_time = str(feature['ACQ_TIME']).zfill(4)
        acq_datetime = f"{feature['ACQ_DATE']}{acq_time}"
        date = datetime.strptime(acq_datetime, '%Y-%m-%d%H%M')

        return {
            'date': date,
            'cdate': date.strftime('%Y-%m-%d'),
            'ctime': date.strftime('%H:%M:%S'),
            'satellite': self.get_satellite(feature['SATELLITE']),
            'confidence': self.get_confidence(feature['CONFIDENCE']),
            'frp': Decimal(str(feature['FRP'])),
            'brightness_ti4': Decimal(str(feature['BRIGHT_TI4'])),
            'brightness_ti5': Decimal(str(feature['BRIGHT_TI5'])),
            'scan': Decimal(str(feature['SCAN'])),
            'track': Decimal(str(feature['TRACK'])),
            'version': str(feature['VERSION']),
            'night': feature['DAYNIGHT'] == 'N',
            'geometry': geom,
        }
