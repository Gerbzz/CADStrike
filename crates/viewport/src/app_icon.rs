//! CADStrike application mark: renders the approved first-party PWDS CADStrike icon
//! (`assets/branding/CADStrike-128.rgba`, 128x128 straight-alpha RGBA) at any requested square
//! size in `1..=2048`.

const SRC_SIZE: usize = 128;
const RAW_128: &[u8] = include_bytes!("../../../assets/branding/CADStrike-128.rgba");

/// Return the CADStrike application icon as row-major, straight-alpha RGBA pixels.
///
/// Returns an error unless `size` is in `1..=2048`; the returned buffer is `size * size * 4` bytes.
pub fn rgba(size: usize) -> Result<Vec<u8>, String> {
    if !(1..=2048).contains(&size) {
        return Err("icon size must be 1..=2048".into());
    }
    if RAW_128.len() != SRC_SIZE * SRC_SIZE * 4 {
        return Err("embedded CADStrike-128.rgba has unexpected byte length".into());
    }
    if size == SRC_SIZE {
        return Ok(RAW_128.to_vec());
    }

    // Premultiplied-safe box/bilinear resampling so transparent corners stay clean with zero dark halo.
    let mut out = Vec::with_capacity(size * size * 4);
    let scale = SRC_SIZE as f32 / size as f32;
    let src_max = (SRC_SIZE - 1) as f32;

    for y in 0..size {
        if size < SRC_SIZE {
            // Area box filter when downsampling for crisp small sizes (16, 24, 32, 48, 64).
            let y0 = (y as f32 * scale).floor() as usize;
            let y1 = (((y + 1) as f32 * scale).ceil() as usize).min(SRC_SIZE).max(y0 + 1);
            for x in 0..size {
                let x0 = (x as f32 * scale).floor() as usize;
                let x1 = (((x + 1) as f32 * scale).ceil() as usize).min(SRC_SIZE).max(x0 + 1);
                let mut pr = 0.0f32;
                let mut pg = 0.0f32;
                let mut pb = 0.0f32;
                let mut pa = 0.0f32;
                let mut count = 0.0f32;
                for sy in y0..y1 {
                    for sx in x0..x1 {
                        let idx = (sy * SRC_SIZE + sx) * 4;
                        let a = f32::from(RAW_128[idx + 3]) / 255.0;
                        pr += f32::from(RAW_128[idx]) * a;
                        pg += f32::from(RAW_128[idx + 1]) * a;
                        pb += f32::from(RAW_128[idx + 2]) * a;
                        pa += a;
                        count += 1.0;
                    }
                }
                let avg_a = pa / count;
                if avg_a <= 1e-6 {
                    out.extend_from_slice(&[0, 0, 0, 0]);
                } else {
                    let inv = 1.0 / pa;
                    out.push((pr * inv).round().clamp(0.0, 255.0) as u8);
                    out.push((pg * inv).round().clamp(0.0, 255.0) as u8);
                    out.push((pb * inv).round().clamp(0.0, 255.0) as u8);
                    out.push((avg_a * 255.0).round().clamp(0.0, 255.0) as u8);
                }
            }
        } else {
            // Premultiplied bilinear filter when upsampling.
            let sy = ((y as f32 + 0.5) * scale - 0.5).clamp(0.0, src_max);
            let y0 = sy.floor() as usize;
            let y1 = (y0 + 1).min(SRC_SIZE - 1);
            let fy = sy - y0 as f32;
            for x in 0..size {
                let sx = ((x as f32 + 0.5) * scale - 0.5).clamp(0.0, src_max);
                let x0 = sx.floor() as usize;
                let x1 = (x0 + 1).min(SRC_SIZE - 1);
                let fx = sx - x0 as f32;
                let weights = [
                    (x0, y0, (1.0 - fx) * (1.0 - fy)),
                    (x1, y0, fx * (1.0 - fy)),
                    (x0, y1, (1.0 - fx) * fy),
                    (x1, y1, fx * fy),
                ];
                let (mut pr, mut pg, mut pb, mut pa) = (0.0f32, 0.0f32, 0.0f32, 0.0f32);
                for (px, py, w) in weights {
                    let idx = (py * SRC_SIZE + px) * 4;
                    let a = f32::from(RAW_128[idx + 3]) / 255.0;
                    pr += f32::from(RAW_128[idx]) * a * w;
                    pg += f32::from(RAW_128[idx + 1]) * a * w;
                    pb += f32::from(RAW_128[idx + 2]) * a * w;
                    pa += a * w;
                }
                if pa <= 1e-6 {
                    out.extend_from_slice(&[0, 0, 0, 0]);
                } else {
                    out.push((pr / pa).round().clamp(0.0, 255.0) as u8);
                    out.push((pg / pa).round().clamp(0.0, 255.0) as u8);
                    out.push((pb / pa).round().clamp(0.0, 255.0) as u8);
                    out.push((pa * 255.0).round().clamp(0.0, 255.0) as u8);
                }
            }
        }
    }
    Ok(out)
}

#[cfg(test)]
mod tests {
    #[test]
    fn cadstrike_mark_has_transparent_corners_and_opaque_body_at_all_standard_sizes() {
        for size in [16, 24, 32, 48, 64, 128, 256] {
            let pixels = super::rgba(size).expect("valid size");
            assert_eq!(pixels.len(), size * size * 4);
            let px = |x: usize, y: usize| pixels[(y * size + x) * 4..(y * size + x) * 4 + 4].to_vec();
            assert_eq!(px(0, 0)[3], 0, "top-left corner must stay transparent at {size}px");
            assert_eq!(px(size - 1, size - 1)[3], 0, "bottom-right corner must stay transparent at {size}px");
            assert!(pixels.as_chunks::<4>().0.iter().any(|p| p[3] == 255), "icon must have opaque pixels at {size}px");
        }
        assert!(super::rgba(0).is_err());
        assert!(super::rgba(2049).is_err());
    }

    #[test]
    fn exact_128_matches_embedded_approved_derivative() {
        let pixels = super::rgba(128).expect("128px");
        assert_eq!(pixels.as_slice(), super::RAW_128);
    }
}
