# Ikeriop Studios: Website

Helle Glas-Website mit Scroll-Reise: Die Startseite altert von 2026 bis 1999, eine Glasscheibe macht sie
wieder modern, danach fliegt die Kamera über eine 3D-Stadt.

**Öffnen:** Ordner komplett herunterladen und `index.html` doppelklicken. Der Ordner `assets/` muss daneben liegen.
Kein Build, keine Installation, keine fremden Server.

| Datei | Inhalt |
|---|---|
| `index.html` | Inhalt und Gestaltung |
| `assets/seite.js` | Ablauf der Scroll-Reise. Zeiten stehen oben unter `T` (in Bildschirmhöhen) |
| `assets/glas`, `assets/stadt` | Gerenderte Bildfolgen, `w` für Querformat, `t` für Hochformat. `w2`/`t2` ist die volle Auflösung, sie blendet beim Anhalten ein |
| `werkzeug/` | Blender-Skripte, mit denen die Bilder entstanden sind |
| `impressum.html`, `datenschutz.html` | Vorlagen, gelbe Stellen müssen ausgefüllt werden |

## Higgsfield-Videos

Vier Stellen in `index.html` sind mit `HIGGSFIELD VIDEO` markiert (Hero und drei Leistungen).
Video in `assets/` legen, Zeile einkommentieren, fertig. Empfehlung: MP4 (H.264), ohne Ton, unter 6 MB.

## Bilder neu rendern

```bash
pip install bpy pillow
python werkzeug/stadt.py wide out 48 all 1 8   # Modus, Ordner, Anzahl, Bilder, Größe, Samples
python werkzeug/glas.py wide out 24 all 1 14
```

## Vor der Veröffentlichung

- [ ] `impressum.html` und `datenschutz.html` ausfüllen
- [ ] `og:image` im `<head>` mit der echten Domain eintragen
