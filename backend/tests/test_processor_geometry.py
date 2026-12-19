import numpy as np

from app.processors.mediapipe_opencv import MediaPipeOpenCVProcessor


def test_landmarks_are_clamped_to_image_bounds():
    class Point:
        def __init__(self, x, y):
            self.x = x
            self.y = y

    class Face:
        landmark = [Point(-0.2, 0.5), Point(1.2, 1.4)]

    class Result:
        multi_face_landmarks = [Face()]

    points = MediaPipeOpenCVProcessor._landmarks(Result(), 100, 80)
    assert points.tolist() == [[0, 40], [99, 79]]


def test_delaunay_mesh_contains_triangles_for_grid():
    points = np.array(
        [(x, y) for y in (10, 30, 50, 70) for x in (10, 30, 50, 70)],
        dtype=np.int32,
    )
    triangles = MediaPipeOpenCVProcessor._triangles(points, 100, 100)
    assert len(triangles) >= 10
    assert all(len(set(triangle)) == 3 for triangle in triangles)


def test_empty_face_result_fails_clearly():
    class Result:
        multi_face_landmarks = []

    try:
        MediaPipeOpenCVProcessor._landmarks(Result(), 100, 100)
    except ValueError as exc:
        assert "No clear face" in str(exc)
    else:
        raise AssertionError("Expected a clear face-detection error")
