#!/usr/bin/env python3
"""Avisa a keyd-app-broker de cuál es la ventana activa (atajos por aplicación).

Sustituye a keyd-application-mapper en X11: aquel toma como "activa" cualquier
ventana con _NET_WM_STATE_ABOVE (p. ej. polybar), así que nunca aplicaba las
reglas. Este lee _NET_ACTIVE_WINDOW, que mantiene el gestor de ventanas.

No habla con keyd directamente (eso exigiría estar en el grupo keyd, que
equivale a root): solo manda "<clase>\t<título>" al servicio keyd-app-broker,
que elige y aplica las reglas de /etc/keyd-app-broker/app.conf.
"""
import socket, sys, time

import Xlib.display, Xlib.error, Xlib.X

SOCK = "/run/keyd-app-broker/socket"


def log(msg):
    print(msg, flush=True)


def tell_broker(cls, title):
    clean = lambda s: s.replace("\t", " ").replace("\n", " ")[:200]
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
        s.settimeout(3)
        s.connect(SOCK)
        s.sendall(f"{clean(cls)}\t{clean(title)}\n".encode())
        return s.recv(256).decode().strip()


class Mapper:
    def __init__(self):
        self.dpy = Xlib.display.Display()
        self.root = self.dpy.screen().root
        self.NET_ACTIVE = self.dpy.intern_atom("_NET_ACTIVE_WINDOW")
        self.NET_WM_NAME = self.dpy.intern_atom("_NET_WM_NAME")
        self.root.change_attributes(event_mask=Xlib.X.PropertyChangeMask)
        self.last = None

    def active_window(self):
        prop = self.root.get_full_property(self.NET_ACTIVE, Xlib.X.AnyPropertyType)
        if not prop or not prop.value or not prop.value[0]:
            return None
        return self.dpy.create_resource_object("window", prop.value[0])

    def window_info(self, win):
        cls = win.get_wm_class()
        title = ""
        try:
            p = win.get_full_property(self.NET_WM_NAME, Xlib.X.AnyPropertyType)
            title = p.value.decode("utf8", "replace") if p else (win.get_wm_name() or "")
        except Exception:
            pass
        return (cls[1] if cls else "root"), title

    def update(self):
        try:
            win = self.active_window()
            cls, title = self.window_info(win) if win else ("root", "")
        except Xlib.error.XError:
            return                       # ventana cerrada entre medias
        try:
            reply = tell_broker(cls, title)
        except OSError as e:
            log(f"keyd-app-broker no responde: {e}")
            return
        if reply != self.last:
            log(f"activa: {cls} -> {reply}")
            self.last = reply

    def run(self):
        self.update()
        while True:
            ev = self.dpy.next_event()
            if ev.type == Xlib.X.PropertyNotify and ev.atom == self.NET_ACTIVE:
                self.update()


def main():
    while True:
        try:
            Mapper().run()
        except Exception as e:           # X caído / keyd reiniciado: reintentar
            log(f"error: {e!r}; reintentando en 3 s")
            time.sleep(3)


if __name__ == "__main__":
    main()
