"""Painting look as a pre-graded file (house standard section 2: paint texture, readable faces).

Usage: python -I paint.py <in.jpg> <out.jpg>
Edge-preserving smoothing + stylization blended back over the original, slightly darker, less saturated, with a vignette.
"""
import sys
import cv2
import numpy as np

src, dst = sys.argv[1], sys.argv[2]
im = cv2.imread(src)
sm = cv2.edgePreservingFilter(im, flags=cv2.RECURS_FILTER, sigma_s=40, sigma_r=0.35)
st = cv2.stylization(im, sigma_s=50, sigma_r=0.3)
out = cv2.addWeighted(sm, 0.55, st, 0.45, 0)
hsv = cv2.cvtColor(out, cv2.COLOR_BGR2HSV).astype(np.float32)
hsv[..., 1] *= 0.82          # saturation -18%
hsv[..., 2] *= 0.9           # exposure a touch down
out = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR)
h, w = out.shape[:2]
y, x = np.ogrid[:h, :w]
r = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2)
vig = np.clip(1 - 0.55 * np.clip(r - 0.55, 0, 1) ** 1.4, 0, 1)[..., None]
cv2.imwrite(dst, (out * vig).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
