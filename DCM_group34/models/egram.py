from dataclasses import dataclass
from typing import List
import datetime

@dataclass
class EgramDataPoint:
    timestamp: datetime.datetime
    atrial_signal: float
    ventricular_signal: float
    marker: str = ""  # Paced, Sensed, etc.

class EgramData:
    def __init__(self):
        self.data_points: List[EgramDataPoint] = []
        self.sampling_rate = 10000  # Hz
    
    def add_data_point(self, atrial: float, ventricular: float, marker: str = ""):
        point = EgramDataPoint(
            timestamp=datetime.datetime.now(),
            atrial_signal=atrial,
            ventricular_signal=ventricular,
            marker=marker
        )
        self.data_points.append(point)
    
    def get_recent_data(self, duration_seconds: int = 10):
        cutoff_time = datetime.datetime.now() - datetime.timedelta(seconds=duration_seconds)
        return [point for point in self.data_points if point.timestamp > cutoff_time]