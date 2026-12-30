//! Collected glyph artwork. Caption geometry adapted from VectorCraft (MIT OR Apache-2.0).
use egui::{Color32, Pos2, Rect, Stroke, Ui, pos2, vec2};
use solidcraft_ui_kit::icons::glyphs::Glyphs;
use solidcraft_ui_kit::window_chrome::Caption;

/// [`Glyphs::transport`]: a history transport mark centred on `c`.
pub fn transport_glyph(p: &egui::Painter, c: egui::Pos2, what: &str, col: Color32) {
    let tri = |dir: f32, dx: f32| {
        let pts = vec![pos2(c.x + dx - 4.0 * dir, c.y - 5.0), pos2(c.x + dx + 4.0 * dir, c.y), pos2(c.x + dx - 4.0 * dir, c.y + 5.0)];
        p.add(egui::Shape::convex_polygon(pts, col, Stroke::NONE));
    };
    let bar = |dx: f32| p.line_segment([pos2(c.x + dx, c.y - 5.0), pos2(c.x + dx, c.y + 5.0)], Stroke::new(1.6, col));
    match what {
        "first" => {
            bar(-5.0);
            tri(-1.0, 1.0);
        }
        "back" => tri(-1.0, 0.0),
        "forward" => tri(1.0, 0.0),
        // Play History: larger than the step arrows so it doesn't read as Forward, and two bars
        // while it plays.
        "play" => {
            let pts = vec![pos2(c.x - 4.5, c.y - 7.0), pos2(c.x + 6.5, c.y), pos2(c.x - 4.5, c.y + 7.0)];
            p.add(egui::Shape::convex_polygon(pts, col, Stroke::NONE));
        }
        "pause" => {
            for dx in [-3.0, 3.0] {
                p.rect_filled(Rect::from_center_size(pos2(c.x + dx, c.y), vec2(3.0, 12.0)), 0.5, col);
            }
        }
        _ => {
            tri(1.0, -1.0);
            bar(5.0);
        }
    }
}

/// [`Glyphs::caption`]: a window caption button's mark centred on `at`.
pub fn paint_glyph(ui: &Ui, c: Caption, maximized: bool, at: egui::Pos2, s: Stroke) {
    let p = ui.painter();
    let g = Rect::from_center_size(at, vec2(10.0, 10.0));
    match c {
        Caption::Minimize => {
            p.line_segment([g.left_center(), g.right_center()], s);
        }
        // Restore: a front square with the corner of the one behind it.
        Caption::Maximize if maximized => {
            let front = Rect::from_min_max(g.min + vec2(0.0, 2.0), g.max - vec2(2.0, 0.0));
            p.rect_stroke(front, 0.0, s, egui::StrokeKind::Middle);
            p.line(vec![g.min + vec2(2.0, 2.0), g.min + vec2(2.0, 0.0), g.right_top(), g.max - vec2(0.0, 2.0), g.max - vec2(2.0, 2.0)], s);
        }
        Caption::Maximize => {
            p.rect_stroke(g, 0.0, s, egui::StrokeKind::Middle);
        }
        Caption::Close => {
            p.line_segment([g.left_top(), g.right_bottom()], s);
            p.line_segment([g.right_top(), g.left_bottom()], s);
        }
    }
}

/// [`Glyphs::badge`]: the `lock`, `pin` or `free` status badge in `r`.
pub fn badge(p: &egui::Painter, r: Rect, name: &str, c: Color32) {
    let s = Stroke::new(1.3, c);
    match name {
        "lock" => {
            let body = Rect::from_min_max(pos2(r.left() + 1.5, r.center().y - 0.5), pos2(r.right() - 1.5, r.bottom() - 0.5));
            p.rect_filled(body, 1.5, c);
            let top = pos2(r.center().x, r.top() + 4.0);
            p.add(egui::Shape::line(
                (0..=8)
                    .map(|k| {
                        let a = std::f32::consts::PI * (k as f32 / 8.0);
                        pos2(top.x - 3.2 * a.cos(), top.y - 3.2 * a.sin() + 1.0)
                    })
                    .chain([pos2(top.x + 3.2, body.top())])
                    .collect(),
                s,
            ));
            p.line_segment([pos2(top.x - 3.2, top.y + 1.0), pos2(top.x - 3.2, body.top())], s);
        }
        "pin" => {
            let head = pos2(r.center().x + 2.0, r.top() + 4.0);
            p.circle_filled(head, 3.2, c);
            p.line_segment([head, pos2(r.left() + 1.5, r.bottom() - 1.0)], Stroke::new(1.6, c));
        }
        // Free: an arrow with a dashed tail, for a placement that can still move. Drawn pointing
        // right on a 24-unit grid, then turned to point up and right along the square's diagonal,
        // where it has the most room. It is moved 1.75 units towards its head, so the wide tail
        // and the pointed head stand equally far from the centre, and scaled by 1.2 to fill `r`.
        // Each piece is convex and clockwise like the other glyphs; the turn keeps that.
        "free" => {
            let u = r.width().min(r.height()) / 24.0 * 1.2 * std::f32::consts::FRAC_1_SQRT_2;
            let at = |x: f32, y: f32| {
                let (along, across) = (x - 12.0 + 1.75, y - 12.0);
                r.center() + vec2(along + across, across - along) * u
            };
            let fill = |pts: &[(f32, f32)]| {
                p.add(egui::Shape::convex_polygon(pts.iter().map(|&(x, y)| at(x, y)).collect(), c, Stroke::NONE));
            };
            // Two dashes, then the shaft and the head.
            for (left, right) in [(1.0, 3.6), (5.6, 8.2), (10.2, 14.5)] {
                fill(&[(left, 8.5), (right, 8.5), (right, 15.5), (left, 15.5)]);
            }
            fill(&[(13.5, 4.0), (23.0, 12.0), (13.5, 20.0)]);
        }
        _ => {}
    }
}

/// [`Glyphs::pin`]: a pin in `r`, upright when `on`.
pub fn pin_icon(p: &egui::Painter, r: Rect, on: bool, col: Color32) {
    let c = r.center();
    let (sin, cos) = if on { (0.0, 1.0) } else { std::f32::consts::FRAC_PI_4.sin_cos() };
    // Local coordinates: the pin points down, its head on top.
    let at = |x: f32, y: f32| c + vec2(x * cos - y * sin, x * sin + y * cos);
    let head = vec![at(-2.5, -7.0), at(2.5, -7.0), at(3.0, -2.0), at(-3.0, -2.0)];
    let stroke = Stroke::new(1.4, col);
    if on {
        p.add(egui::Shape::convex_polygon(head, col, stroke));
    } else {
        p.add(egui::Shape::closed_line(head, stroke));
    }
    p.line_segment([at(-5.5, -2.0), at(5.5, -2.0)], stroke);
    p.line_segment([at(0.0, -2.0), at(0.0, 7.0)], stroke);
}

/// A breadcrumb separator ("Sketch › Create"): a thin chevron about 3 by 6 px, centred on `c`.
/// Drawn rather than typed, because a font's "›" sits on the baseline in some languages
/// (Japanese), where it reads as a comma.
pub fn breadcrumb(p: &egui::Painter, c: egui::Pos2, col: Color32) {
    let s = Stroke::new(1.0, col);
    p.line_segment([pos2(c.x - 1.5, c.y - 3.0), pos2(c.x + 1.5, c.y)], s);
    p.line_segment([pos2(c.x + 1.5, c.y), pos2(c.x - 1.5, c.y + 3.0)], s);
}

/// The CADStrike geometric emblem in its colours, 20 points high, centred on `c` (the application bar).
pub fn brand_mark(p: &egui::Painter, c: Pos2) {
    let teal_light = Color32::from_rgb(45, 212, 191);
    let teal_mid = Color32::from_rgb(20, 184, 166);
    let orange_accent = Color32::from_rgb(249, 115, 22);
    brand_mark_styled(p, c, 20.0, [teal_light, teal_mid, orange_accent], true);
}

/// The CADStrike geometric emblem as a single quiet silhouette, without seam lines.
pub fn brand_mark_silhouette(p: &egui::Painter, c: Pos2, height: f32, ink: Color32) {
    brand_mark_styled(p, c, height, [ink; 3], false);
}

/// Clean-room CADStrike precision diamond-prism + drafting-axis emblem.
fn brand_mark_styled(p: &egui::Painter, c: Pos2, height: f32, colours: [Color32; 3], edges: bool) {
    let r = height * 0.46;
    let [light, mid, accent] = colours;
    let top = pos2(c.x, c.y - r);
    let right = pos2(c.x + r * 0.88, c.y - r * 0.36);
    let lower_right = pos2(c.x + r * 0.88, c.y + r * 0.42);
    let bottom = pos2(c.x, c.y + r);
    let lower_left = pos2(c.x - r * 0.88, c.y + r * 0.42);
    let left = pos2(c.x - r * 0.88, c.y - r * 0.36);
    let center = pos2(c.x, c.y + r * 0.04);

    // Three clean hexagonal isometric facets + CAD precision center dot
    p.add(egui::Shape::convex_polygon(vec![top, right, center, left], light, Stroke::NONE));
    p.add(egui::Shape::convex_polygon(vec![left, center, bottom, lower_left], mid, Stroke::NONE));
    p.add(egui::Shape::convex_polygon(vec![right, lower_right, bottom, center], accent, Stroke::NONE));

    if !edges {
        return;
    }
    let seam = Stroke::new((height * 0.065).max(1.0), solidcraft_theme::Tokens::get().app_bar);
    p.line_segment([left, center], seam);
    p.line_segment([right, center], seam);
    p.line_segment([bottom, center], seam);
    p.add(egui::Shape::closed_line(vec![top, right, lower_right, bottom, lower_left, left], seam));
}

/// [`Glyphs::cross`]: a cross filling `r`.
pub fn cross(p: &egui::Painter, r: Rect, s: Stroke) {
    p.line_segment([r.left_top(), r.right_bottom()], s);
    p.line_segment([r.right_top(), r.left_bottom()], s);
}

/// SolidCraft's code-drawn glyphs, as the kit draws them ([`solidcraft_ui_kit::icons::glyphs`]).
pub static GLYPHS: Glyphs = Glyphs {
    transport: transport_glyph,
    caption: paint_glyph,
    badge,
    pin: pin_icon,
    cross,
    breadcrumb,
    axis_tip: crate::compass::axis_tip_scaled,
    axis_radius: crate::compass::AXIS_RADIUS,
    pointer: crate::pointer::paint,
    brand_mark: brand_mark_silhouette,
};

/// Make [`GLYPHS`] the glyphs the kit draws, once per process; calling it again does nothing.
pub fn install() {
    solidcraft_ui_kit::icons::glyphs::install(&GLYPHS);
}
