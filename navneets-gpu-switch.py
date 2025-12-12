#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                     NAVNEET'S GPU SWITCHER                                   ║
║                                                                              ║
║  Made with ❤️ by Navneet Singh                                               ║
║                                                                              ║
║  A beautiful Apple-style dark UI for managing NVIDIA Optimus GPUs            ║
║  Auto-indexes installed apps, per-app GPU preferences, system-wide switching║
║                                                                              ║
║  GitHub: https://github.com/navneetsingh                                     ║
║  Version: 1.0.0                                                              ║
║  License: MIT                                                                ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

__author__ = "Navneet Singh"
__version__ = "1.0.0"
__license__ = "MIT"

import subprocess
import os
import json
import glob
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, GLib

CONFIG_DIR = os.path.expanduser("~/.config/navneet-gpu")
CONFIG_FILE = os.path.join(CONFIG_DIR, "apps.json")

def run(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.DEVNULL).strip()
    except:
        return ""

def get_installed_apps():
    """Scan .desktop files for installed apps"""
    apps = []
    dirs = [
        "/usr/share/applications",
        "/usr/local/share/applications",
        os.path.expanduser("~/.local/share/applications"),
        "/var/lib/flatpak/exports/share/applications",
        os.path.expanduser("~/.local/share/flatpak/exports/share/applications"),
    ]
    
    seen = set()
    for d in dirs:
        if not os.path.exists(d):
            continue
        for f in glob.glob(os.path.join(d, "*.desktop")):
            try:
                name = None
                exec_cmd = None
                no_display = False
                icon = None
                
                with open(f, 'r', errors='ignore') as file:
                    for line in file:
                        line = line.strip()
                        if line.startswith("Name=") and not name:
                            name = line[5:]
                        elif line.startswith("Exec="):
                            exec_cmd = line[5:].split()[0]
                            exec_cmd = exec_cmd.replace("%U", "").replace("%u", "").replace("%F", "").replace("%f", "").strip()
                        elif line.startswith("NoDisplay=true"):
                            no_display = True
                        elif line.startswith("Icon="):
                            icon = line[5:]
                
                if name and exec_cmd and not no_display and name not in seen:
                    seen.add(name)
                    apps.append({"name": name, "command": exec_cmd, "icon": icon})
            except:
                continue
    
    apps.sort(key=lambda x: x["name"].lower())
    return apps

def load_config():
    if not os.path.exists(CONFIG_DIR):
        os.makedirs(CONFIG_DIR)
    if not os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'w') as f:
            json.dump({"gpu_apps": {}}, f)
    try:
        with open(CONFIG_FILE) as f:
            data = json.load(f)
            if "gpu_apps" not in data:
                data["gpu_apps"] = {}
            return data
    except:
        return {"gpu_apps": {}}

def save_config(cfg):
    if not os.path.exists(CONFIG_DIR):
        os.makedirs(CONFIG_DIR)
    with open(CONFIG_FILE, 'w') as f:
        json.dump(cfg, f, indent=2)

def get_gpu_mode():
    r = run("envycontrol --query 2>/dev/null")
    if "integrated" in r.lower(): return "integrated"
    if "nvidia" in r.lower(): return "nvidia"
    return "hybrid"

def get_gpu_stats():
    t = run("nvidia-smi --query-gpu=temperature.gpu --format=csv,noheader 2>/dev/null")
    u = run("nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader 2>/dev/null")
    m = run("nvidia-smi --query-gpu=memory.used --format=csv,noheader 2>/dev/null")
    p = run("nvidia-smi --query-gpu=power.draw --format=csv,noheader 2>/dev/null")
    if not t: return None
    return {"temp": t, "util": u, "mem": m, "power": p}

CSS = """
* { font-family: -apple-system, "SF Pro Display", sans-serif; }
window { background-color: #000; }
.title { font-size: 20px; font-weight: 700; color: #fff; }
.subtitle { font-size: 12px; color: #666; margin-bottom: 16px; }
.section { font-size: 11px; font-weight: 600; color: #888; letter-spacing: 1px; margin: 12px 0 8px 0; }
.card { background-color: #1c1c1e; border-radius: 10px; padding: 10px 12px; margin: 3px 0; }
.card-title { font-size: 13px; font-weight: 500; color: #fff; }
.badge-nvidia { background-color: #30d158; color: #000; border-radius: 4px; padding: 2px 6px; font-size: 9px; font-weight: 600; }
.badge-intel { background-color: #0a84ff; color: #fff; border-radius: 4px; padding: 2px 6px; font-size: 9px; font-weight: 600; }
.badge-none { background-color: #3a3a3c; color: #888; border-radius: 4px; padding: 2px 6px; font-size: 9px; font-weight: 600; }
.btn { background-color: #2c2c2e; color: #fff; border: none; border-radius: 6px; padding: 6px 12px; font-size: 12px; }
.btn:hover { background-color: #3c3c3e; }
.btn-nvidia { background-color: #30d158; color: #000; }
.btn-intel { background-color: #0a84ff; color: #fff; }
.btn-small { padding: 4px 8px; font-size: 10px; }
.entry { background-color: #2c2c2e; color: #fff; border: none; border-radius: 6px; padding: 6px 10px; font-size: 12px; }
.stat { font-size: 12px; color: #30d158; font-family: monospace; }
.status { font-size: 11px; color: #ff9f0a; margin: 6px 0; }
.search { background-color: #1c1c1e; color: #fff; border: none; border-radius: 8px; padding: 10px 14px; font-size: 14px; }
.mode-active { background-color: #30d158; color: #000; }
.app-count { font-size: 10px; color: #666; }
.credits { font-size: 10px; color: #555; margin-top: 8px; }
"""

class GPULauncher(Gtk.Window):
    def __init__(self):
        super().__init__(title="Navneet's GPU Switcher")
        self.set_default_size(420, 650)
        self.set_resizable(True)
        
        css = Gtk.CssProvider()
        css.load_from_data(CSS.encode())
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        
        self.config = load_config()
        self.current_mode = get_gpu_mode()
        self.all_apps = []
        self.filtered_apps = []
        
        main = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        main.set_margin_top(20)
        main.set_margin_bottom(20)
        main.set_margin_start(16)
        main.set_margin_end(16)
        
        # Header
        header = Gtk.Box(spacing=8)
        title = Gtk.Label(label="⚡ Navneet's GPU Switcher")
        title.get_style_context().add_class("title")
        title.set_halign(Gtk.Align.START)
        header.pack_start(title, False, False, 0)
        
        refresh_btn = Gtk.Button(label="↻")
        refresh_btn.get_style_context().add_class("btn")
        refresh_btn.set_tooltip_text("Refresh apps")
        refresh_btn.connect("clicked", lambda x: self.scan_apps())
        header.pack_end(refresh_btn, False, False, 0)
        main.pack_start(header, False, False, 0)
        
        subtitle = Gtk.Label(label="Set GPU preference for your apps")
        subtitle.get_style_context().add_class("subtitle")
        subtitle.set_halign(Gtk.Align.START)
        main.pack_start(subtitle, False, False, 0)
        
        # GPU Mode
        mode_box = Gtk.Box(spacing=6)
        mode_box.get_style_context().add_class("card")
        
        mode_label = Gtk.Label(label="GPU:")
        mode_label.get_style_context().add_class("card-title")
        mode_box.pack_start(mode_label, False, False, 0)
        
        self.mode_value = Gtk.Label(label=self.current_mode.upper())
        self.mode_value.get_style_context().add_class("stat")
        mode_box.pack_start(self.mode_value, False, False, 0)
        
        mode_btns = Gtk.Box(spacing=4)
        mode_btns.set_halign(Gtk.Align.END)
        
        self.btn_int = Gtk.Button(label="Intel")
        self.btn_int.get_style_context().add_class("btn")
        self.btn_int.get_style_context().add_class("btn-small")
        self.btn_int.get_style_context().add_class("btn-intel")
        self.btn_int.connect("clicked", lambda x: self.switch_gpu("integrated"))
        mode_btns.pack_start(self.btn_int, False, False, 0)
        
        self.btn_hyb = Gtk.Button(label="Hybrid")
        self.btn_hyb.get_style_context().add_class("btn")
        self.btn_hyb.get_style_context().add_class("btn-small")
        self.btn_hyb.connect("clicked", lambda x: self.switch_gpu("hybrid"))
        mode_btns.pack_start(self.btn_hyb, False, False, 0)
        
        self.btn_nv = Gtk.Button(label="NVIDIA")
        self.btn_nv.get_style_context().add_class("btn")
        self.btn_nv.get_style_context().add_class("btn-small")
        self.btn_nv.get_style_context().add_class("btn-nvidia")
        self.btn_nv.connect("clicked", lambda x: self.switch_gpu("nvidia"))
        mode_btns.pack_start(self.btn_nv, False, False, 0)
        
        mode_box.pack_end(mode_btns, False, False, 0)
        main.pack_start(mode_box, False, False, 0)
        
        self.status_label = Gtk.Label(label="")
        self.status_label.get_style_context().add_class("status")
        self.status_label.set_halign(Gtk.Align.START)
        main.pack_start(self.status_label, False, False, 0)
        
        # GPU Stats
        stats_box = Gtk.Box()
        stats_box.get_style_context().add_class("card")
        self.stats_label = Gtk.Label(label="Loading GPU stats...")
        self.stats_label.get_style_context().add_class("stat")
        self.stats_label.set_halign(Gtk.Align.START)
        stats_box.pack_start(self.stats_label, False, False, 0)
        main.pack_start(stats_box, False, False, 0)
        
        # Search
        section = Gtk.Label(label="INSTALLED APPS")
        section.get_style_context().add_class("section")
        section.set_halign(Gtk.Align.START)
        main.pack_start(section, False, False, 0)
        
        self.search_entry = Gtk.Entry()
        self.search_entry.set_placeholder_text("🔍 Search apps...")
        self.search_entry.get_style_context().add_class("search")
        self.search_entry.connect("changed", self.on_search)
        main.pack_start(self.search_entry, False, False, 4)
        
        self.app_count = Gtk.Label(label="")
        self.app_count.get_style_context().add_class("app-count")
        self.app_count.set_halign(Gtk.Align.START)
        main.pack_start(self.app_count, False, False, 0)
        
        # Apps list
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.set_vexpand(True)
        
        self.apps_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        scroll.add(self.apps_box)
        main.pack_start(scroll, True, True, 4)
        
        # Credits footer
        credits = Gtk.Label(label="Made with ❤️ by Navneet Singh")
        credits.get_style_context().add_class("credits")
        credits.set_halign(Gtk.Align.CENTER)
        main.pack_end(credits, False, False, 0)
        
        self.add(main)
        self.scan_apps()
        self.refresh_stats()
        self.update_mode_buttons()
        GLib.timeout_add_seconds(3, self.refresh_stats)
    
    def scan_apps(self):
        self.status_label.set_label("Scanning apps...")
        self.all_apps = get_installed_apps()
        self.filter_apps("")
        self.status_label.set_label(f"Found {len(self.all_apps)} apps")
    
    def filter_apps(self, query):
        query = query.lower()
        if query:
            self.filtered_apps = [a for a in self.all_apps if query in a["name"].lower()]
        else:
            self.filtered_apps = self.all_apps
        self.refresh_apps()
    
    def on_search(self, entry):
        self.filter_apps(entry.get_text())
    
    def update_mode_buttons(self):
        for btn in [self.btn_int, self.btn_hyb, self.btn_nv]:
            btn.get_style_context().remove_class("mode-active")
        
        if self.current_mode == "integrated":
            self.btn_int.get_style_context().add_class("mode-active")
        elif self.current_mode == "nvidia":
            self.btn_nv.get_style_context().add_class("mode-active")
        else:
            self.btn_hyb.get_style_context().add_class("mode-active")
    
    def switch_gpu(self, mode):
        self.status_label.set_label(f"Switching to {mode}...")
        
        def do_switch():
            try:
                r = subprocess.run(["pkexec", "envycontrol", "-s", mode], 
                                 capture_output=True, text=True, timeout=60)
                if r.returncode == 0:
                    GLib.idle_add(self.on_switch_done, f"✓ {mode.upper()} mode set. Reboot required.")
                else:
                    GLib.idle_add(self.on_switch_done, "Cancelled")
            except:
                GLib.idle_add(self.on_switch_done, "Cancelled")
        
        import threading
        threading.Thread(target=do_switch, daemon=True).start()
    
    def on_switch_done(self, msg):
        self.status_label.set_label(msg)
        self.current_mode = get_gpu_mode()
        self.mode_value.set_label(self.current_mode.upper())
        self.update_mode_buttons()
    
    def set_app_gpu(self, app_name, gpu):
        if gpu:
            self.config["gpu_apps"][app_name] = gpu
        elif app_name in self.config["gpu_apps"]:
            del self.config["gpu_apps"][app_name]
        save_config(self.config)
        self.refresh_apps()
    
    def launch_app(self, app):
        gpu_pref = self.config["gpu_apps"].get(app["name"])
        
        if gpu_pref == "nvidia" and self.current_mode == "integrated":
            self.status_label.set_label(f"⚠ Switch to NVIDIA/Hybrid first!")
            return
        elif gpu_pref == "intel" and self.current_mode == "nvidia":
            self.status_label.set_label(f"⚠ Switch to Intel/Hybrid first!")
            return
        
        subprocess.Popen(app["command"], shell=True, 
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.status_label.set_label(f"▶ {app['name']}")
    
    def refresh_apps(self):
        for child in self.apps_box.get_children():
            self.apps_box.remove(child)
        
        self.app_count.set_label(f"{len(self.filtered_apps)} apps")
        
        for app in self.filtered_apps[:100]:
            row = Gtk.Box(spacing=6)
            row.get_style_context().add_class("card")
            
            name_btn = Gtk.Button(label=app["name"])
            name_btn.set_relief(Gtk.ReliefStyle.NONE)
            name_btn.get_style_context().add_class("card-title")
            name_btn.set_halign(Gtk.Align.START)
            name_btn.set_hexpand(True)
            name_btn.connect("clicked", lambda x, a=app: self.launch_app(a))
            row.pack_start(name_btn, True, True, 0)
            
            gpu_pref = self.config["gpu_apps"].get(app["name"])
            
            if gpu_pref == "nvidia":
                badge = Gtk.Label(label="NVIDIA")
                badge.get_style_context().add_class("badge-nvidia")
            elif gpu_pref == "intel":
                badge = Gtk.Label(label="INTEL")
                badge.get_style_context().add_class("badge-intel")
            else:
                badge = Gtk.Label(label="DEFAULT")
                badge.get_style_context().add_class("badge-none")
            row.pack_start(badge, False, False, 0)
            
            btns = Gtk.Box(spacing=2)
            
            nv_btn = Gtk.Button(label="N")
            nv_btn.get_style_context().add_class("btn")
            nv_btn.get_style_context().add_class("btn-small")
            if gpu_pref == "nvidia":
                nv_btn.get_style_context().add_class("btn-nvidia")
            nv_btn.set_tooltip_text("Set NVIDIA")
            nv_btn.connect("clicked", lambda x, n=app["name"]: self.set_app_gpu(n, "nvidia" if self.config["gpu_apps"].get(n) != "nvidia" else None))
            btns.pack_start(nv_btn, False, False, 0)
            
            int_btn = Gtk.Button(label="I")
            int_btn.get_style_context().add_class("btn")
            int_btn.get_style_context().add_class("btn-small")
            if gpu_pref == "intel":
                int_btn.get_style_context().add_class("btn-intel")
            int_btn.set_tooltip_text("Set Intel")
            int_btn.connect("clicked", lambda x, n=app["name"]: self.set_app_gpu(n, "intel" if self.config["gpu_apps"].get(n) != "intel" else None))
            btns.pack_start(int_btn, False, False, 0)
            
            row.pack_end(btns, False, False, 0)
            self.apps_box.pack_start(row, False, False, 0)
        
        self.apps_box.show_all()
    
    def refresh_stats(self):
        stats = get_gpu_stats()
        if stats:
            self.stats_label.set_label(f"{stats['temp']}°C  ·  {stats['util']}  ·  {stats['mem']}  ·  {stats['power']}")
        else:
            self.stats_label.set_label("GPU offline or power-saving")
        return True

if __name__ == "__main__":
    win = GPULauncher()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()
