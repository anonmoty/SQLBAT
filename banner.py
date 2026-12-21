from core.utils import color
import os
import shutil

VERSION = "2.0.0"
BANNER = r"""
     ███████  ██████  ██      ██████   █████  ████████
  ██      ██    ██ ██      ██   ██ ██   ██    ██
  ███████ ██    ██ ██      ██████  ███████    ██
       ██ ██ ▄▄ ██ ██      ██   ██ ██   ██    ██
  ███████  ██████  ███████ ██████  ██   ██    ██
         ▀▀▀▀
   ╔═════════════════════════════════════════════╗
   ║   SQLBAT v2.0 — SQL FRAMEWORK               ║
   ║   Termux · Kali · Python3 · stdlib only     ║
   ║   Multi-vector · Full extraction            ║
   ║   Authorized LAB use only                   ║
   ╚═════════════════════════════════════════════╝
"""


def show_banner():
    # 1) pehle terminal clear
    os.system("clear")
    # 2) MAXOD-style voice intro (print + espeak)
    intro = [
        ("SEVER LOADING....", "SEVER LOADING"),
        ("SERVER LOGIN....", "SERVER LOGIN"),
        ("*HEY USER, HOW ARE YOU?*", "*HEY USER, HOW ARE YOU?*"),
        ("*WELCOME OUR PLATFORM DEVELOPER MAXOD*", "*WELCOME OUR PLATFORM DEVELOPER MAXOD*"),
    ]
    for shown, spoken in intro:
        print(color(shown, "green"))
        os.system('espeak -a 300 "%s"' % spoken)
    # 3) hacker banner — wahi wala art, red colour, seedha middle me
    width = shutil.get_terminal_size((80, 24)).columns
    for line in BANNER.splitlines():
        print(color(line.center(width), "red"))
    print(color(f"    [+] sqlbat v{VERSION} ready — 'help' for commands\n", "cyan"))
