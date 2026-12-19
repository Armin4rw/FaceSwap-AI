from __future__ import annotations

import asyncio
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from PIL import Image, ImageOps

from .base import ImageProcessor


class MediaPipeOpenCVProcessor(ImageProcessor):
    """Consent-gated, local geometry-based face compositing prototype.

    This processor does not identify a person. It maps facial mesh geometry
    from the authorized source image onto the authorized target image.
    Every result receives a visible synthetic-edit label.
    """

    name = "mediapipe-opencv"
    version = "0.1.0"
    license_id = "Apache-2.0 (MediaPipe) + Apache-2.0 (OpenCV)"

    def __init__(self) -> None:
        self._mesh = mp.solutions.face_mesh

    @staticmethod
    def _read_rgb(path: Path) -> np.ndarray:
        with Image.open(path) as image:
            image = ImageOps.exif_transpose(image).convert("RGB")
            return np.asarray(image)

    @staticmethod
    def _landmarks(mesh_result, width: int, height: int) -> np.ndarray:
        if not mesh_result.multi_face_landmarks:
            raise ValueError("No clear face was detected in one of the images")
        face = mesh_result.multi_face_landmarks[0]
        return np.array(
            [(min(max(int(point.x * width), 0), width - 1),
              min(max(int(point.y * height), 0), height - 1)) for point in face.landmark],
            dtype=np.int32,
        )

    @staticmethod
    def _triangles(points: np.ndarray, width: int, height: int) -> list[tuple[int, int, int]]:
        subdiv = cv2.Subdiv2D((0, 0, width, height))
        for x, y in points:
            x = min(max(int(x), 0), width - 1)
            y = min(max(int(y), 0), height - 1)
            try:
                subdiv.insert((x, y))
            except cv2.error:
                pass
        raw = subdiv.getTriangleList()
        lookup = {(int(x), int(y)): i for i, (x, y) in enumerate(points)}
        result = []
        for triangle in raw:
            coords = [(int(round(triangle[i])), int(round(triangle[i + 1]))) for i in (0, 2, 4)]
            ids = [lookup.get(point) for point in coords]
            if all(index is not None for index in ids) and len(set(ids)) == 3:
                result.append(tuple(ids))
        return list(dict.fromkeys(result))

    @staticmethod
    def _warp_triangle(source: np.ndarray, output: np.ndarray,
                       source_points: np.ndarray, target_points: np.ndarray) -> None:
        source_rect = cv2.boundingRect(np.float32([source_points]))
        target_rect = cv2.boundingRect(np.float32([target_points]))
        sx, sy, sw, sh = source_rect
        tx, ty, tw, th = target_rect
        if min(sw, sh, tw, th) <= 0:
            return
        source_crop = source[sy:sy + sh, sx:sx + sw]
        source_local = np.float32([[p[0] - sx, p[1] - sy] for p in source_points])
        target_local = np.float32([[p[0] - tx, p[1] - ty] for p in target_points])
        matrix = cv2.getAffineTransform(source_local, target_local)
        warped = cv2.warpAffine(
            source_crop, matrix, (tw, th),
            flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101
        )
        mask = np.zeros((th, tw, 3), dtype=np.float32)
        cv2.fillConvexPoly(mask, np.int32(target_local), (1.0, 1.0, 1.0), 16, 0)
        region = output[ty:ty + th, tx:tx + tw]
        if region.shape[:2] != warped.shape[:2]:
            return
        output[ty:ty + th, tx:tx + tw] = (
            region * (1.0 - mask) + warped.astype(np.float32) * mask
        ).astype(np.uint8)

    def _process_sync(self, source_path: Path, target_path: Path, output_dir: Path) -> Path:
        source_rgb = self._read_rgb(source_path)
        target_rgb = self._read_rgb(target_path)
        sh, sw = source_rgb.shape[:2]
        th, tw = target_rgb.shape[:2]
        with self._mesh.FaceMesh(
            static_image_mode=True, max_num_faces=1, refine_landmarks=True,
            min_detection_confidence=0.65
        ) as detector:
            source_result = detector.process(source_rgb)
            target_result = detector.process(target_rgb)
        source_points = self._landmarks(source_result, sw, sh)
        target_points = self._landmarks(target_result, tw, th)
        if len(source_points) != len(target_points):
            raise ValueError("Face landmark models returned incompatible geometry")

        output = target_rgb.copy()
        triangles = self._triangles(target_points, tw, th)
        if len(triangles) < 20:
            raise ValueError("Could not build a stable face mesh")
        for a, b, c in triangles:
            self._warp_triangle(
                source_rgb, output,
                source_points[[a, b, c]].astype(np.float32),
                target_points[[a, b, c]].astype(np.float32),
            )

        hull = cv2.convexHull(target_points)
        mask = np.zeros((th, tw), dtype=np.uint8)
        cv2.fillConvexPoly(mask, hull, 255)
        center = tuple(np.mean(hull[:, 0, :], axis=0).astype(int))
        blended = cv2.seamlessClone(
            cv2.cvtColor(output, cv2.COLOR_RGB2BGR),
            cv2.cvtColor(target_rgb, cv2.COLOR_RGB2BGR),
            mask, center, cv2.NORMAL_CLONE
        )
        result = cv2.cvtColor(blended, cv2.COLOR_BGR2RGB)
        pil = Image.fromarray(result)
        # Visible provenance label: do not silently present synthetic edits as originals.
        from PIL import ImageDraw, ImageFont
        draw = ImageDraw.Draw(pil)
        label = "AI-EDITED"
        font = ImageFont.load_default()
        box = draw.textbbox((12, 12), label, font=font)
        draw.rectangle((8, 8, box[2] + 16, box[3] + 16), fill=(20, 20, 20))
        draw.text((12, 12), label, fill=(255, 255, 255), font=font)
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / "result.jpg"
        pil.save(output_path, format="JPEG", quality=95, optimize=True)
        return output_path

    async def process(self, source: Path, target: Path, output_dir: Path) -> Path:
        return await asyncio.to_thread(self._process_sync, source, target, output_dir)
