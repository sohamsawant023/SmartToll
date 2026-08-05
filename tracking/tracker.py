import math
from typing import Dict, List, Tuple

class VehicleTracker:
    def __init__(self, max_disappeared: int = 50, max_distance: int = 50):
        self.next_object_id = 0
        self.objects: Dict[int, Tuple[int, int]] = {}
        self.disappeared: Dict[int, int] = {}
        self.max_disappeared = max_disappeared
        self.max_distance = max_distance

    def register(self, centroid: Tuple[int, int]):
        self.objects[self.next_object_id] = centroid
        self.disappeared[self.next_object_id] = 0
        self.next_object_id += 1

    def deregister(self, object_id: int):
        del self.objects[object_id]
        del self.disappeared[object_id]

    def update(self, rects: List[Tuple[int, int, int, int]]) -> Dict[int, Tuple[int, int]]:
        if len(rects) == 0:
            for object_id in list(self.disappeared.keys()):
                self.disappeared[object_id] += 1
                if self.disappeared[object_id] > self.max_disappeared:
                    self.deregister(object_id)
            return self.objects

        input_centroids = []
        for (startX, startY, endX, endY) in rects:
            cX = int((startX + endX) / 2.0)
            cY = int((startY + endY) / 2.0)
            input_centroids.append((cX, cY))

        if len(self.objects) == 0:
            for i in range(0, len(input_centroids)):
                self.register(input_centroids[i])
        else:
            object_ids = list(self.objects.keys())
            object_centroids = list(self.objects.values())

            # Compute distances between each pair of object centroids and input centroids
            D = [[math.dist(object_centroids[i], input_centroids[j]) for j in range(len(input_centroids))] for i in range(len(object_centroids))]

            used_rows = set()
            used_cols = set()

            # Find the smallest distances
            for _ in range(min(len(object_centroids), len(input_centroids))):
                min_val = float('inf')
                min_row = -1
                min_col = -1
                for r in range(len(D)):
                    if r in used_rows:
                        continue
                    for c in range(len(D[r])):
                        if c in used_cols:
                            continue
                        if D[r][c] < min_val:
                            min_val = D[r][c]
                            min_row = r
                            min_col = c
                
                if min_val > self.max_distance:
                    break
                
                object_id = object_ids[min_row]
                self.objects[object_id] = input_centroids[min_col]
                self.disappeared[object_id] = 0

                used_rows.add(min_row)
                used_cols.add(min_col)

            unused_rows = set(range(len(object_centroids))) - used_rows
            unused_cols = set(range(len(input_centroids))) - used_cols

            for row in unused_rows:
                object_id = object_ids[row]
                self.disappeared[object_id] += 1
                if self.disappeared[object_id] > self.max_disappeared:
                    self.deregister(object_id)

            for col in unused_cols:
                self.register(input_centroids[col])

        return self.objects
