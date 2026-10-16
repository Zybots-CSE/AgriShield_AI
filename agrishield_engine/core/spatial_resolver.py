"""
spatial_resolver.py
Offline Pure-Python Ray-Casting Point-in-Polygon Spatial Resolver & Context Manager.
Resolves GPS coordinates to NRMC Agro-Ecological Region (AER), district, terrain,
and DOA recommended crops with zero external C-GIS dependencies.
"""

import json
import sqlite3
from datetime import datetime
from typing import Optional, Dict, Any, Tuple
from agrishield_engine.config import NRMC_GEOJSON_PATH, SQLITE_DB_PATH, AER_SUMMARY_PATH


class SpatialAERResolver:
    def __init__(self, geojson_path=NRMC_GEOJSON_PATH, sqlite_path=SQLITE_DB_PATH, aer_summary_path=AER_SUMMARY_PATH):
        self.sqlite_path = sqlite_path
        self.features = []
        
        # Load and pre-index GeoJSON features with bounding boxes
        with open(geojson_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            
        for feat in data.get("features", []):
            props = feat.get("properties", {})
            geom = feat.get("geometry", {})
            if geom and props.get("zone_code") != "WATER_OR_COASTAL":
                bbox = self._compute_bbox(geom)
                self.features.append({
                    "props": props,
                    "geometry": geom,
                    "bbox": bbox  # (min_lon, min_lat, max_lon, max_lat)
                })

        # Load AER summary lookup
        with open(aer_summary_path, "r", encoding="utf-8") as f:
            self.aer_summary = json.load(f)

    def _compute_bbox(self, geom: Dict[str, Any]) -> Tuple[float, float, float, float]:
        coords = []
        g_type = geom.get("type")
        if g_type == "Polygon":
            for ring in geom.get("coordinates", []):
                coords.extend(ring)
        elif g_type == "MultiPolygon":
            for poly in geom.get("coordinates", []):
                for ring in poly:
                    coords.extend(ring)
        if not coords:
            return (0.0, 0.0, 0.0, 0.0)
        lons = [p[0] for p in coords]
        lats = [p[1] for p in coords]
        return (min(lons), min(lats), max(lons), max(lats))

    def _point_in_ring(self, x: float, y: float, ring) -> bool:
        inside = False
        n = len(ring)
        p1x, p1y = ring[0]
        for i in range(1, n + 1):
            p2x, p2y = ring[i % n]
            if y > min(p1y, p2y):
                if y <= max(p1y, p2y):
                    if x <= max(p1x, p2x):
                        if p1y != p2y:
                            xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                        if p1x == p2x or x <= xinters:
                            inside = not inside
            p1x, p1y = p2x, p2y
        return inside

    def _point_in_polygon(self, x: float, y: float, poly_coords) -> bool:
        if not poly_coords:
            return False
        # Must be inside exterior ring
        if not self._point_in_ring(x, y, poly_coords[0]):
            return False
        # Must not be inside any interior ring / hole
        for hole in poly_coords[1:]:
            if self._point_in_ring(x, y, hole):
                return False
        return True

    def resolve_gps(self, lat: float, lon: float) -> Optional[Dict[str, Any]]:
        for f in self.features:
            bbox = f["bbox"]
            if not (bbox[0] <= lon <= bbox[2] and bbox[1] <= lat <= bbox[3]):
                continue
            geom = f["geometry"]
            g_type = geom.get("type")
            coords = geom.get("coordinates", [])

            if g_type == "Polygon":
                if self._point_in_polygon(lon, lat, coords):
                    return f["props"]
            elif g_type == "MultiPolygon":
                for poly in coords:
                    if self._point_in_polygon(lon, lat, poly):
                        return f["props"]
        return None

    def resolve_by_admin(self, district: str, gnd_name: Optional[str] = None) -> Optional[Dict[str, Any]]:
        conn = sqlite3.connect(self.sqlite_path)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        
        aer_code = None
        if gnd_name:
            cur.execute(
                "SELECT aer_code FROM gnd_lookup WHERE district LIKE ? AND gnd_name LIKE ? LIMIT 1;",
                (f"%{district}%", f"%{gnd_name}%")
            )
            row = cur.fetchone()
            if row:
                aer_code = row["aer_code"]

        if not aer_code:
            cur.execute(
                "SELECT aer_code FROM gnd_lookup WHERE district LIKE ? LIMIT 1;",
                (f"%{district}%",)
            )
            row = cur.fetchone()
            if row:
                aer_code = row["aer_code"]

        conn.close()
        if aer_code and aer_code in self.aer_summary:
            return self.aer_summary[aer_code]
        return None

    def get_district_for_coords(self, lat: float, lon: float, fallback_district: Optional[str] = None) -> str:
        if fallback_district:
            return fallback_district
        
        # Approximate district centroids if not supplied
        # Sri Lanka bounding boxes per district
        district_centers = {
            "Anuradhapura": (8.31, 80.40),
            "Polonnaruwa": (7.94, 81.01),
            "Kurunegala": (7.48, 80.36),
            "Kandy": (7.29, 80.63),
            "Nuwara Eliya": (6.97, 80.78),
            "Badulla": (6.99, 81.05),
            "Ampara": (7.29, 81.67),
            "Batticaloa": (7.73, 81.69),
            "Trincomalee": (8.58, 81.23),
            "Jaffna": (9.66, 80.02),
            "Kilinochchi": (9.38, 80.40),
            "Mannar": (8.98, 79.91),
            "Vavuniya": (8.75, 80.50),
            "Mullaitivu": (9.26, 80.81),
            "Matale": (7.47, 80.62),
            "Puttalam": (8.03, 79.82),
            "Gampaha": (7.09, 80.00),
            "Colombo": (6.92, 79.86),
            "Kalutara": (6.58, 79.96),
            "Galle": (6.05, 80.21),
            "Matara": (5.94, 80.53),
            "Hambantota": (6.12, 81.12),
            "Kegalle": (7.25, 80.34),
            "Ratnapura": (6.68, 80.40),
            "Monaragala": (6.87, 81.35)
        }
        best_dist = 999.0
        best_district = "Anuradhapura"
        for name, (clat, clon) in district_centers.items():
            d = (clat - lat)**2 + (clon - lon)**2
            if d < best_dist:
                best_dist = d
                best_district = name
        return best_district

    @staticmethod
    def determine_season(season_override: str = "auto") -> str:
        if season_override and season_override.lower() in ["maha", "yala"]:
            return season_override.upper()
        
        # Maha: Sept 15 - March 14; Yala: March 15 - Sept 14
        now = datetime.now()
        month = now.month
        day = now.day
        if (month == 9 and day >= 15) or (month in [10, 11, 12, 1, 2]) or (month == 3 and day < 15):
            return "MAHA"
        else:
            return "YALA"
