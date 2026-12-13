#!/usr/bin/env python3
import os
import sys
import math

PRELOAD = "/usr/lib64/libgtk4-layer-shell.so"
if os.environ.get("LD_PRELOAD") != PRELOAD:
    os.environ["LD_PRELOAD"] = PRELOAD
    os.execv(sys.executable, [sys.executable] + sys.argv)

import cairo
import configparser
import subprocess
import threading
import time

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Gtk4LayerShell", "1.0")
from gi.repository import Gtk, GdkPixbuf, GLib, Gtk4LayerShell
import OpenGL.GL as gl

WALLPAPER = {
    "day": os.path.expanduser("~/Pictures/art/art more like goals/89204270_p11.jpg"),
    "night": os.path.expanduser(
        "~/Pictures/art/art more like goals/sample_4c2e98facc856eb70fdd3da9e707b70b16e5a479.jpg"
    ),
}
CAVA = os.path.expanduser("~/.local/bin/cava")
if not os.path.exists(CAVA):
    CAVA = "cava"


def read_class():
    try:
        cfg = configparser.ConfigParser()
        cfg.read(os.path.expanduser("~/.local/share/yadm/repo.git/config"))
        return cfg.get("local", "class", fallback="day").strip() or "day"
    except Exception:
        return "day"


THEME = read_class()
NIGHT = THEME == "night"
WALLPAPER_PATH = WALLPAPER["night" if NIGHT else "day"]

audio = [0.0, 0.0, 0.0]
audio_lock = threading.Lock()

CAVA_CONFIG = """
[general]
framerate=20
bars=16

[output]
method=raw
raw_target=/dev/stdout
data_format=ascii
ascii_max_range=100
channels=mono

[smoothing]
noise_reduction=1
monstercat=1
waves=0
"""


def frequency_band(values, low_hz, high_hz):
    n = len(values)
    log_min = math.log(50)
    step = math.log(10000 / 50) / n
    lo, hi = math.log(low_hz), math.log(high_hz)

    total = weight = 0.0
    for i, value in enumerate(values):
        left = log_min + i * step
        right = left + step
        overlap = max(0.0, min(right, hi) - max(left, lo))
        total += value * overlap
        weight += overlap

    return total / weight if weight else 0.0


def audio_worker():
    global audio
    while True:
        proc = None
        try:
            proc = subprocess.Popen(
                [CAVA, "-p", "/dev/stdin"],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                text=True,
                bufsize=1,
            )
            proc.stdin.write(CAVA_CONFIG)
            proc.stdin.close()

            for line in proc.stdout:
                parts = [int(x) for x in line.strip().strip(";").split(";") if x]
                if len(parts) < 8:
                    continue
                values = [x / 100.0 for x in parts]
                n = len(values)

                bass = frequency_band(values, 20, 600)
                with audio_lock:
                    audio = [bass, 0.0, 0.0]
        except Exception:
            time.sleep(1)
        finally:
            if proc is not None:
                try:
                    proc.kill()
                except Exception:
                    pass
        time.sleep(1)


VERT = """#version 300 es
layout(location=0) in vec2 pos;
void main() {
    gl_Position = vec4(pos, 0.0, 1.0);
}
"""

FRAG = """#version 300 es
precision highp float;

uniform vec2 u_res;
uniform float u_time;
uniform float u_theme;
uniform vec3 u_audio;
uniform sampler2D u_tex;

out vec4 fragColor;

float hash(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

mat2 rot(float a) {
    return mat2(cos(a), -sin(a), sin(a), cos(a));
}

float petal(vec2 p, vec2 c, float size, float angle, float spin) {
    float face = abs(cos(spin));
    vec2 q = rot(angle) * (p - c);
    q.x /= max(face, 0.18);
    q.y /= 1.75;
    q /= size;
    float w = 0.58 * (1.0 - q.y * q.y);
    float d = max(abs(q.x) - w, abs(q.y) - 1.0);
    return smoothstep(0.10, -0.10, d) * smoothstep(0.05, 0.22, face);
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_res;
    float ar = u_res.x / u_res.y;
    vec2 p = uv - 0.5;
    p.x *= ar;

    vec3 col;
    if (u_theme > 0.5) {
        vec2 wuv = uv;
        wuv.y = 1.0 - wuv.y;

        vec2 cd = wuv - 0.5;
        float energy = clamp(u_audio.x + u_audio.y + u_audio.z, 0.0, 30.0) * 0.05;
        col.r = texture(u_tex, wuv).r;
        col.g = texture(u_tex, 0.5 + cd * (1.0 - energy * 0.6)).g;
        col.b = texture(u_tex, 0.5 + cd * (1.0 - energy)).b;

        col = mix(col, col * vec3(1.14, 0.72, 0.86), 0.18);
        col *= 1.05;
    } else {
        vec2 wuv = uv;
        wuv.y = 1.0 - wuv.y;
        col = texture(u_tex, wuv).rgb;
    }

    float petalMask = 0.0;

    for (int i = 0; i < 14; i++) {
        float fi = float(i);
        float speed = 0.010 + 0.018 * hash(vec2(fi, 1.7));
        float y = fract(hash(vec2(fi, 3.1)) + u_time * speed);
        float x = hash(vec2(fi, 5.3)) + sin(u_time * 0.22 + fi * 2.3) * 0.05;
        vec2 c = vec2((x - 0.5) * ar, (0.5 - y) * 1.30 + 0.10);
        float size = 0.004 + 0.020 * pow(hash(vec2(fi, 7.9)), 2.2);
        float ang = u_time * (0.25 + 0.55 * hash(vec2(fi, 9.2))) + fi;
        float spin = u_time * (0.80 + 0.90 * hash(vec2(fi, 11.3))) + fi * 1.7;
        petalMask += petal(p, c, size, ang, spin);
    }

    for (int i = 0; i < 7; i++) {
        float fi = float(i) + 40.0;
        float speed = 0.022 + 0.030 * hash(vec2(fi, 1.7));
        float y = fract(hash(vec2(fi, 3.1)) + u_time * speed);
        float x = hash(vec2(fi, 5.3)) + sin(u_time * 0.30 + fi * 2.3) * 0.08;
        vec2 c = vec2((x - 0.5) * ar, (0.5 - y) * 1.30 + 0.10);
        float size = 0.012 + 0.020 * pow(hash(vec2(fi, 7.9)), 1.5);
        float ang = u_time * (0.35 + 0.65 * hash(vec2(fi, 9.2))) + fi;
        float spin = u_time * (0.80 + 1.00 * hash(vec2(fi, 11.3))) + fi * 2.1;
        petalMask += petal(p, c, size, ang, spin);
    }

    vec3 petalCol = mix(vec3(1.0, 0.82, 0.90), vec3(1.0, 0.32, 0.48), u_theme);
    float petalAlpha = smoothstep(0.04, 0.22, petalMask);
    col = mix(col, petalCol, petalAlpha);

    if (u_theme > 0.5) {
        float glow = smoothstep(0.85, 0.0, length(p - vec2(sin(u_time * 0.2) * 0.20, -0.18)));
        col += vec3(0.35, 0.02, 0.08) * glow * (0.14 + u_audio.z * 0.55);

        float vig = smoothstep(1.30, 0.25, length(p));
        col *= mix(0.62, 1.0, vig);
        col += (hash(gl_FragCoord.xy + u_time) - 0.5) * (0.016 + 0.018 * u_theme);
    }

    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
"""


def theme_worker(app):
    last = app.theme
    while True:
        theme = read_class()
        if theme != last:
            last = theme
            app.pending_theme = theme
        time.sleep(0.5)


class ShaderBg(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="meow.shader-bg")
        self.win = None
        self.area = None
        self.prog = 0
        self.vao = 0
        self.tex = 0
        self.uniforms = {}
        self.started = time.monotonic()
        self.theme = THEME
        self.night = NIGHT
        self.pending_wallpaper = None
        self.pending_theme = None

    def do_activate(self):
        win = Gtk.ApplicationWindow(application=self)
        self.win = win
        win.set_decorated(False)

        Gtk4LayerShell.init_for_window(win)
        Gtk4LayerShell.set_layer(win, Gtk4LayerShell.Layer.BACKGROUND)
        for edge in (
            Gtk4LayerShell.Edge.TOP,
            Gtk4LayerShell.Edge.BOTTOM,
            Gtk4LayerShell.Edge.LEFT,
            Gtk4LayerShell.Edge.RIGHT,
        ):
            Gtk4LayerShell.set_anchor(win, edge, True)
        Gtk4LayerShell.set_exclusive_zone(win, -1)
        Gtk4LayerShell.set_namespace(win, "shader-bg")
        Gtk4LayerShell.set_keyboard_mode(win, Gtk4LayerShell.KeyboardMode.NONE)

        area = Gtk.GLArea()
        self.area = area
        area.set_use_es(True)
        area.set_auto_render(False)
        area.set_hexpand(True)
        area.set_vexpand(True)
        win.set_child(area)

        area.connect("realize", self.on_realize)
        area.connect("render", self.on_render)

        threading.Thread(target=audio_worker, daemon=True).start()
        threading.Thread(target=theme_worker, args=(self,), daemon=True).start()
        GLib.timeout_add(1000 // 24, self.tick)
        win.present()

    def compile_shader(self, source, kind):
        shader = gl.glCreateShader(kind)
        gl.glShaderSource(shader, source)
        gl.glCompileShader(shader)
        if not gl.glGetShaderiv(shader, gl.GL_COMPILE_STATUS):
            print(gl.glGetShaderInfoLog(shader).decode(), file=sys.stderr)
            raise RuntimeError("shader compile failed")
        return shader

    def on_realize(self, area):
        area.make_current()
        print("GL:", gl.glGetString(gl.GL_VERSION), file=sys.stderr)

        vert = self.compile_shader(VERT, gl.GL_VERTEX_SHADER)
        frag = self.compile_shader(FRAG, gl.GL_FRAGMENT_SHADER)
        prog = gl.glCreateProgram()
        gl.glAttachShader(prog, vert)
        gl.glAttachShader(prog, frag)
        gl.glLinkProgram(prog)
        if not gl.glGetProgramiv(prog, gl.GL_LINK_STATUS):
            print(gl.glGetProgramInfoLog(prog).decode(), file=sys.stderr)
            raise RuntimeError("shader link failed")
        self.prog = prog
        for name in ("u_res", "u_time", "u_theme", "u_audio", "u_tex"):
            self.uniforms[name] = gl.glGetUniformLocation(prog, name)

        self.vao = gl.glGenVertexArrays(1)
        gl.glBindVertexArray(self.vao)
        vbo = gl.glGenBuffers(1)
        gl.glBindBuffer(gl.GL_ARRAY_BUFFER, vbo)
        import struct

        gl.glBufferData(
            gl.GL_ARRAY_BUFFER,
            24,
            struct.pack("6f", -1.0, -1.0, 3.0, -1.0, -1.0, 3.0),
            gl.GL_STATIC_DRAW,
        )
        gl.glEnableVertexAttribArray(0)
        gl.glVertexAttribPointer(0, 2, gl.GL_FLOAT, False, 0, None)

        self.load_texture(WALLPAPER_PATH)

        surface = self.win.get_surface()
        if surface is not None:
            surface.set_input_region(cairo.Region())

    def load_texture(self, path):
        if self.tex:
            gl.glDeleteTextures([self.tex])
        pix = GdkPixbuf.Pixbuf.new_from_file(path)
        pix = pix.scale_simple(1920, 1080, GdkPixbuf.InterpType.BILINEAR)
        width = pix.get_width()
        height = pix.get_height()
        channels = pix.get_n_channels()
        stride = pix.get_rowstride()
        fmt = gl.GL_RGBA if channels == 4 else gl.GL_RGB

        self.tex = gl.glGenTextures(1)
        gl.glBindTexture(gl.GL_TEXTURE_2D, self.tex)
        gl.glPixelStorei(gl.GL_UNPACK_ALIGNMENT, 1)
        gl.glPixelStorei(gl.GL_UNPACK_ROW_LENGTH, stride // channels)
        gl.glTexImage2D(
            gl.GL_TEXTURE_2D,
            0,
            fmt,
            width,
            height,
            0,
            fmt,
            gl.GL_UNSIGNED_BYTE,
            pix.get_pixels(),
        )
        gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_MIN_FILTER, gl.GL_LINEAR)
        gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_MAG_FILTER, gl.GL_LINEAR)
        gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_WRAP_S, gl.GL_CLAMP_TO_EDGE)
        gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_WRAP_T, gl.GL_CLAMP_TO_EDGE)

    def on_render(self, area, context):
        if not self.prog:
            return False
        area.make_current()
        if not hasattr(self, "sized"):
            self.sized = True
            print("area", area.get_width(), area.get_height(), file=sys.stderr)
        width = area.get_width() * area.get_scale_factor()
        height = area.get_height() * area.get_scale_factor()
        gl.glViewport(0, 0, width, height)
        gl.glClearColor(0.0, 0.0, 0.0, 1.0)
        gl.glClear(gl.GL_COLOR_BUFFER_BIT)
        gl.glUseProgram(self.prog)

        if self.pending_wallpaper:
            self.load_texture(self.pending_wallpaper)
            self.pending_wallpaper = None

        with audio_lock:
            a = audio.copy()

        gl.glUniform2f(self.uniforms["u_res"], float(width), float(height))
        gl.glUniform1f(self.uniforms["u_time"], time.monotonic() - self.started)
        gl.glUniform1f(self.uniforms["u_theme"], 1.0 if self.night else 0.0)
        gl.glUniform3f(self.uniforms["u_audio"], float(a[0]), float(a[1]), float(a[2]))
        gl.glUniform1i(self.uniforms["u_tex"], 0)

        gl.glActiveTexture(gl.GL_TEXTURE0)
        gl.glBindTexture(gl.GL_TEXTURE_2D, self.tex)
        gl.glBindVertexArray(self.vao)
        gl.glDrawArrays(gl.GL_TRIANGLES, 0, 3)
        return True

    def tick(self):
        if self.pending_theme:
            theme = self.pending_theme
            self.pending_theme = None
            self.theme = theme
            self.night = theme == "night"
            self.pending_wallpaper = WALLPAPER["night" if self.night else "day"]
        if self.area is not None:
            self.area.queue_render()
        return True


if __name__ == "__main__":
    sys.exit(ShaderBg().run(sys.argv))
