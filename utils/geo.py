"""Geographic calculation utilities."""

"""Geographical utilities using pure Python math (no GeoDjango)."""
import math
from typing import Tuple, List, Optional


class GeoUtils:
    """Pure Python geographical calculations."""
    
    @staticmethod
    def haversine_distance(
        lat1: float, lon1: float, lat2: float, lon2: float
    ) -> float:
        """
        Calculate the great-circle distance between two points
        on the Earth using the Haversine formula.
        
        Args:
            lat1, lon1: Latitude and longitude of point 1 in degrees
            lat2, lon2: Latitude and longitude of point 2 in degrees
            
        Returns:
            Distance in kilometers
        """
        R = 6371.0  # Earth's radius in kilometers
        
        # Convert to radians
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        delta_lat = math.radians(lat2 - lat1)
        delta_lon = math.radians(lon2 - lon1)
        
        # Haversine formula
        a = (math.sin(delta_lat / 2) ** 2 + 
             math.cos(lat1_rad) * math.cos(lat2_rad) * 
             math.sin(delta_lon / 2) ** 2)
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        return R * c
    
    @staticmethod
    def calculate_bearing(
        lat1: float, lon1: float, lat2: float, lon2: float
    ) -> float:
        """Calculate the bearing between two points in degrees."""
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        delta_lon = math.radians(lon2 - lon1)
        
        x = math.sin(delta_lon) * math.cos(lat2_rad)
        y = (math.cos(lat1_rad) * math.sin(lat2_rad) - 
             math.sin(lat1_rad) * math.cos(lat2_rad) * math.cos(delta_lon))
        
        bearing = math.atan2(x, y)
        return (math.degrees(bearing) + 360) % 360
    
    @staticmethod
    def get_bounding_box(
        lat: float, lon: float, radius_km: float
    ) -> Tuple[float, float, float, float]:
        """
        Calculate bounding box for a given point and radius.
        
        Returns:
            (min_lat, min_lon, max_lat, max_lon)
        """
        lat_delta = math.degrees(radius_km / 6371.0)
        lon_delta = math.degrees(
            radius_km / (6371.0 * math.cos(math.radians(lat)))
        )
        
        return (
            lat - lat_delta,
            lon - lon_delta,
            lat + lat_delta,
            lon + lon_delta
        )
    
    @staticmethod
    def is_within_radius(
        lat1: float, lon1: float, 
        lat2: float, lon2: float, 
        radius_km: float
    ) -> bool:
        """Check if point 2 is within radius of point 1."""
        return GeoUtils.haversine_distance(lat1, lon1, lat2, lon2) <= radius_km
    
    @staticmethod
    def find_nearest_points(
        reference_lat: float,
        reference_lon: float,
        points: List[Tuple[float, float]],
        max_distance_km: Optional[float] = None,
        max_results: int = 10
    ) -> List[dict]:
        """
        Find nearest points to a reference location.
        
        Args:
            reference_lat, reference_lon: Reference point
            points: List of (lat, lon) tuples with their data
            max_distance_km: Maximum distance filter
            max_results: Maximum number of results
            
        Returns:
            Sorted list of dicts with distance and original point data
        """
        results = []
        
        for point_data in points:
            lat, lon = point_data.get('lat'), point_data.get('lon')
            if lat is None or lon is None:
                continue
                
            distance = GeoUtils.haversine_distance(
                reference_lat, reference_lon, lat, lon
            )
            
            if max_distance_km and distance > max_distance_km:
                continue
            
            results.append({
                **point_data,
                'distance_km': round(distance, 2),
                'bearing': round(
                    GeoUtils.calculate_bearing(
                        reference_lat, reference_lon, lat, lon
                    ), 1
                )
            })
        
        # Sort by distance
        results.sort(key=lambda x: x['distance_km'])
        
        return results[:max_results]
    
    @staticmethod
    def get_intermediate_point(
        lat1: float, lon1: float,
        lat2: float, lon2: float,
        fraction: float = 0.5
    ) -> Tuple[float, float]:
        """Calculate an intermediate point between two coordinates."""
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        lon1_rad = math.radians(lon1)
        lon2_rad = math.radians(lon2)
        
        a = math.sin((1 - fraction) * math.acos(
            math.sin(lat1_rad) * math.sin(lat2_rad) +
            math.cos(lat1_rad) * math.cos(lat2_rad) *
            math.cos(lon2_rad - lon1_rad)
        )) / math.sin(math.acos(
            math.sin(lat1_rad) * math.sin(lat2_rad) +
            math.cos(lat1_rad) * math.cos(lat2_rad) *
            math.cos(lon2_rad - lon1_rad)
        ))
        
        b = math.sin(fraction * math.acos(
            math.sin(lat1_rad) * math.sin(lat2_rad) +
            math.cos(lat1_rad) * math.cos(lat2_rad) *
            math.cos(lon2_rad - lon1_rad)
        )) / math.sin(math.acos(
            math.sin(lat1_rad) * math.sin(lat2_rad) +
            math.cos(lat1_rad) * math.cos(lat2_rad) *
            math.cos(lon2_rad - lon1_rad)
        ))
        
        x = a * math.cos(lat1_rad) * math.cos(lon1_rad) + b * math.cos(lat2_rad) * math.cos(lon2_rad)
        y = a * math.cos(lat1_rad) * math.sin(lon1_rad) + b * math.cos(lat2_rad) * math.sin(lon2_rad)
        z = a * math.sin(lat1_rad) + b * math.sin(lat2_rad)
        
        lat = math.degrees(math.atan2(z, math.sqrt(x**2 + y**2)))
        lon = math.degrees(math.atan2(y, x))
        
        return (lat, lon)


def get_nearby_queryset(model_class, location, distance_km, lat_field='latitude', lon_field='longitude'):
    """
    Get queryset of nearby objects without GeoDjango.
    
    Args:
        model_class: Django model class
        location: Tuple of (latitude, longitude)
        distance_km: Maximum distance in kilometers
        lat_field: Name of latitude field
        lon_field: Name of longitude field
    
    Returns:
        List of model instances sorted by distance
    """
    if not location:
        return model_class.objects.none()
    
    lat, lon = location
    
    # Get bounding box for initial filtering
    lat_delta = math.degrees(distance_km / 6371.0)
    lon_delta = math.degrees(
        distance_km / (6371.0 * math.cos(math.radians(lat)))
    )
    
    # Initial filter using bounding box
    filter_kwargs = {
        f'{lat_field}__gte': lat - lat_delta,
        f'{lat_field}__lte': lat + lat_delta,
    }
    
    if lon_delta > 0:
        filter_kwargs[f'{lon_field}__gte'] = lon - lon_delta
        filter_kwargs[f'{lon_field}__lte'] = lon + lon_delta
    
    queryset = model_class.objects.filter(**filter_kwargs)
    
    # Calculate exact distances and filter
    results = []
    for obj in queryset:
        obj_lat = getattr(obj, lat_field)
        obj_lon = getattr(obj, lon_field)
        
        if obj_lat is not None and obj_lon is not None:
            distance = GeoUtils.haversine_distance(lat, lon, obj_lat, obj_lon)
            
            if distance <= distance_km:
                obj.distance = type('Distance', (), {'km': distance, 'm': distance * 1000})
                results.append(obj)
    
    # Sort by distance
    results.sort(key=lambda x: x.distance.km)
    
    return results


# import math

# from django.contrib.gis.db.models.functions import Distance
# from django.contrib.gis.measure import D


# def haversine_distance(lat1, lon1, lat2, lon2):
#     """Calculate the great circle distance between two points in kilometers."""
#     R = 6371  # Earth's radius in kilometers

#     lat1_rad = math.radians(lat1)
#     lat2_rad = math.radians(lat2)
#     delta_lat = math.radians(lat2 - lat1)
#     delta_lon = math.radians(lon2 - lon1)

#     a = (math.sin(delta_lat / 2) ** 2 + 
#          math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2) ** 2)
#     c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

#     return R * c


# def get_nearby_queryset(model, point, distance_km=None):
#     """Get queryset of objects near a point."""
#     from django.conf import settings
#     distance_km = distance_km or getattr(settings, "NEARBY_ATTRACTION_DISTANCE_KM", 10.0)

#     return model.objects.filter(
#         location__distance_lte=(point, D(km=distance_km))
#     ).annotate(
#         distance=Distance("location", point)
#     ).order_by("distance")
