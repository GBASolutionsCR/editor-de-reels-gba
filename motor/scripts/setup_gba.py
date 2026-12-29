#!/usr/bin/env python3
"""Diagnóstico, instalación aislada y prueba real del Editor GBA (sin privilegios)."""
import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REELS = ROOT / "reels"
VENV = ROOT / ".venv"
PY = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
MODULES = {"numpy": "numpy", "opencv-python-headless": "cv2", "Pillow": "PIL"}
MIN_FREE = 2 * 1024**3


def invoke(cmd, cwd=None, timeout=60):
    try:
        res = subprocess.run([str(x) for x in cmd], cwd=cwd, text=True,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
        return res.returncode, res.stdout.strip(), res.stderr.strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 1, "", str(exc)


def require(cmd, cwd=None):
    subprocess.run([str(x) for x in cmd], cwd=cwd, check=True)


def version(cmd):
    code, out, err = invoke(cmd)
    return code == 0, (out or err).splitlines()[0] if (out or err) else ""


def selected(args):
    return Path(sys.executable) if args.use_current_python else PY


def modules(python, modules_to_check):
    if not python.is_file():
        return {name: (False, "Entorno local no creado") for name in modules_to_check}
    result = {}
    for dist, mod in modules_to_check.items():
        expected = "1.2.1" if dist == "faster-whisper" else None
        snippet = ("import importlib, importlib.metadata as m; "
                   f"importlib.import_module({mod!r}); v=m.version({dist!r}); print(v); "
                   + (f"assert v == {expected!r}, 'Versión requerida: {expected}'" if expected else ("assert tuple(int(x) for x in v.split('.')[:2]) >= (10,2), 'Pillow >=10.2 requerido'" if dist == "Pillow" else "")))
        ok, detail = version([python, "-c", snippet])
        result[dist] = (ok, detail)
    return result


def npm_ready():
    try:
        manifest = json.loads((REELS / "package.json").read_text(encoding="utf-8"))
        lock = json.loads((REELS / "package-lock.json").read_text(encoding="utf-8"))
        problems = []
        for pkg in {**manifest["dependencies"], **manifest["devDependencies"]}:
            actual = json.loads((REELS / "node_modules" / pkg / "package.json").read_text(encoding="utf-8"))["version"]
            expected = lock["packages"]["node_modules/" + pkg]["version"]
            if actual != expected:
                problems.append(f"{pkg}: {actual} != {expected}")
        return not problems, "; ".join(problems) if problems else "Versiones directas coinciden con lockfile; falta probar render."
    except (OSError, KeyError, ValueError) as exc:
        return False, f"Dependencias JS ausentes o incompletas: {exc}"


def diagnosis(args):
    items = []
    def item(name, good, detail, needed=True, action="", status=None):
        items.append({"herramienta": name, "estado": status or ("disponible" if good else "falta"),
                      "necesaria": needed, "detalle": detail, "accion": "" if good else action})

    compatible = (3, 10) <= sys.version_info[:2] <= (3, 12)
    item("Python base 3.10–3.12", compatible, sys.version.split()[0],
         action="Localizar o instalar Python 3.12 de fuente oficial.")
    venv_ok, venv_detail = version([sys.executable, "-c", "import venv, ensurepip; print('venv y ensurepip')"])
    item("venv/ensurepip", venv_ok, venv_detail, action="Instalar soporte venv/pip de este Python.")
    for name in ("ffmpeg", "ffprobe"):
        path = shutil.which(name)
        ok, info = version([path, "-version"]) if path else (False, "No está en PATH")
        item(name, ok, info, action=f"Instalar {name} desde distribución oficial de FFmpeg.")
    ff = shutil.which("ffmpeg")
    if ff:
        missing = []
        for opt, required in (("-encoders", ["libx264", "aac"]),
                              ("-filters", ["loudnorm", "ebur128", "scale", "crop", "fps", "colorbalance", "eq", "curves", "unsharp", "amix", "aformat", "volume", "adelay", "blackdetect", "freezedetect"]),
                              ("-bsfs", ["h264_metadata"])):
            code, out, err = invoke([ff, "-hide_banner", opt])
            if code:
                missing += required
            else:
                import re
                missing += [x for x in required if not re.search(r"(?<!\w)" + re.escape(x) + r"(?!\w)", out)]
        item("Capacidades FFmpeg", not missing, ", ".join(missing) if missing else "Encoders, filtros y metadata necesarios",
             action="Usar distribución FFmpeg completa y volver a verificar.")
    else:
        item("Capacidades FFmpeg", False, "FFmpeg ausente", action="Verificar después de instalar.")
    py = selected(args)
    ok, info = version([py, "-c", "import sys; print(sys.version.split()[0]); assert (3,10)<=sys.version_info[:2]<=(3,12)"]) if py.is_file() else (False, "No existe")
    item("Python del motor" if args.use_current_python else ".venv local", ok, info, action="Crear .venv con install.")
    pip_ok, pip_info = version([py, "-m", "pip", "--version"]) if ok else (False, "Entorno ausente")
    item("pip local", pip_ok, pip_info, not args.use_current_python, action="Crear o reparar entorno virtual, sin instalar globalmente.")
    mods = modules(py, {**MODULES, "faster-whisper": "faster_whisper"})
    for name, (good, info) in mods.items():
        needed = name != "faster-whisper" or args.with_transcription
        item(name, good, info, needed, "Instalar dependencia dentro de .venv.",
             status="opcional" if not needed and not good else None)
    item("Modelo faster-whisper medium", False, "Disponibilidad y transcripción aún no probadas", False,
         "Con autorización, cargar modelo y probar un fragmento hablado.", status="por probar")
    full = args.profile == "full"
    for name in ("node", "npm"):
        path = shutil.which(name)
        ok, info = version([path, "--version"]) if path else (False, "No está en PATH")
        if name == "node" and ok:
            try:
                ok = int(info.lstrip("v").split(".")[0]) >= 20
            except ValueError:
                ok = False
        item(name, ok, info, full, "Verificar versión LTS compatible e instalar desde fuente oficial.",
             status="opcional" if not full and not ok else None)
    ready, detail = npm_ready()
    item("Remotion/React/TypeScript", ready, detail, full, "Ejecutar instalación npm ci local.",
         status="opcional" if not full and not ready else None)
    item("Chromium de Remotion", False, "Solo se confirma mediante render real", False,
         "Autorizar posible descarga; ejecutar smoke --profile full.", status="por probar")
    free = shutil.disk_usage(ROOT).free
    item("Espacio libre", free >= MIN_FREE, f"{free / 1024**3:.1f} GiB; mínimo inicial orientativo 2 GiB, reservar más para modelo/videos",
         action="Liberar espacio o elegir ubicación autorizada.")
    writable = os.access(ROOT, os.W_OK)
    item("Carpeta escribible", writable, "Permiso aparente; la prueba real confirma escritura.", action="Elegir carpeta autorizada.")
    item("Internet/descargas", False, "No se realiza petición de red durante check.", False,
         "Verificar durante una instalación autorizada.", status="por probar")
    item("Git", bool(shutil.which("git")), "Alternativa al ZIP", False, "No hace falta si se usa ZIP.",
         status="opcional" if not shutil.which("git") else None)
    return {"sistema": platform.system(), "arquitectura": platform.machine(), "perfil": args.profile,
            "alcance": "Entorno de ejecución actual; el asistente debe distinguir nube/local",
            "interprete_motor": str(py), "herramientas": items,
            "estado": "DIAGNOSTICO_HECHO", "faltantes": [i["herramienta"] for i in items
                if i["necesaria"] and i["estado"] != "disponible"],
            "nota": "El diagnóstico no equivale a render/transcripción verificados."}


def install(args):
    if not args.approve_install:
        raise SystemExit("Sin autorización: mostrar check y pedir aprobación antes de install --approve-install.")
    if args.use_current_python:
        raise SystemExit("No se permite instalar en el intérprete actual; solo .venv local.")
    d = diagnosis(args)
    base = {"Python base 3.10–3.12", "venv/ensurepip", "ffmpeg", "ffprobe", "Capacidades FFmpeg", "Espacio libre", "Carpeta escribible"}
    if args.profile == "full":
        base |= {"node", "npm"}
    blocked = [i for i in d["faltantes"] if i in base]
    if blocked:
        print(json.dumps(d, indent=2, ensure_ascii=False))
        raise SystemExit("ANTES: resolver herramientas base con el método oficial autorizado: " + ", ".join(blocked))
    if not PY.is_file():
        require([sys.executable, "-m", "venv", VENV])
    elif not version([PY, "-c", "import sys; assert (3,10)<=sys.version_info[:2]<=(3,12)"])[0]:
        raise SystemExit("La .venv existente no es compatible. No se sobrescribe: consultar al usuario.")
    if not version([PY, "-m", "pip", "--version"])[0]:
        require([PY, "-m", "ensurepip"])
    wanted = dict(MODULES)
    if args.with_transcription:
        wanted["faster-whisper"] = "faster_whisper"
    status = modules(PY, wanted)
    requirements = {}
    import re
    for line in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            key = re.split(r"[<>=!~\[; ]", line, maxsplit=1)[0]
            requirements[key] = line
    missing = [requirements[name] for name, (ok, _) in status.items() if not ok]
    if missing:
        require([PY, "-m", "pip", "install", *missing])
    require([PY, "-m", "pip", "check"])
    if args.profile == "full" and not npm_ready()[0]:
        # .cmd requires Windows shell command resolution; fixed command, no user input.
        require(["npm.cmd" if os.name == "nt" else "npm", "ci"], cwd=REELS)
    after = diagnosis(args)
    print(json.dumps(after, indent=2, ensure_ascii=False))
    if after["faltantes"]:
        raise SystemExit("Quedan requisitos pendientes; no declarar instalado.")
    print("Dependencias comprobadas. Ejecutar smoke para verificar el motor.")


def smoke(args):
    d = diagnosis(args)
    if d["faltantes"]:
        print(json.dumps(d, indent=2, ensure_ascii=False))
        raise SystemExit("BLOQUEADO: faltan herramientas requeridas.")
    ident = "gba-smoke-" + args.profile + "-" + uuid.uuid4().hex[:10]
    test = ROOT / ".gba" / ident
    test.mkdir(parents=True)
    src = test / "synthetic.mp4"
    ficha = test / "ficha.json"
    # Señal sintética y barras de prueba; ningún contenido personal ni música.
    require(["ffmpeg", "-v", "error", "-nostdin", "-f", "lavfi", "-i",
             "testsrc2=size=1080x1920:rate=30", "-f", "lavfi", "-i",
             "sine=frequency=440:sample_rate=48000", "-t", "1.5", "-c:v", "libx264",
             "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", src])
    data = json.loads((ROOT.parent / "config/ficha-reel.json").read_text(encoding="utf-8"))
    data.update(id=ident, fuente=str(src), look="natural", modo_prueba=True, aprobado_diseno=False,
                planos=[{"inicio": 0, "fin": 1.3, "protagonista": False}],
                titulos=[{"inicio": 0, "fin": 1.3, "texto": "PRUEBA GBA", "y": 320, "clave": True}],
                palabras=[{"t": "Prueba", "s": 0.1, "e": 0.7}, {"t": "GBA", "s": 0.7, "e": 1.2}],
                claves=["GBA"], portada_seg=0.5,
                backend="remotion" if args.profile == "full" else "ffmpeg-basico")
    ficha.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    require([selected(args), ROOT / "scripts/editar.py", "render", ficha], cwd=ROOT)
    out = ROOT / "out" / ident
    qa = json.loads((out / "qa.json").read_text(encoding="utf-8"))
    for details, expected, label in [(qa, (1080, 1920), "master"), (qa["revision"], (720, 1280), "revision")]:
        v = details["video"]
        assert (v["width"], v["height"]) == expected, f"Resolución incorrecta: {label}"
        assert v["fps"] == "30/1" and v["codec"] == "h264" and v["audio_codec"] == "aac", f"Formato incorrecto: {label}"
        assert v["color_space"] == "bt709" and v["color_primaries"] == "bt709" and v["color_transfer"] == "bt709", f"Color incorrecto: {label}"
        assert details["decodifica"], f"No decodifica: {label}"
        assert (out / (ident + "-" + label + ".mp4")).stat().st_size > 0
    assert (out / "portada.jpg").stat().st_size > 0
    assert (out / "descripcion.txt").stat().st_size > 0
    result = {"estado": "MOTOR_AVANZADO_VERIFICADO" if args.profile == "full" else "MOTOR_BASICO_VERIFICADO",
              "perfil": args.profile, "ruta_qa": str(out / "qa.json"),
              "master": qa["video"], "revision": qa["revision"]["video"],
              "avisos": qa.get("avisos", []) + qa.get("avisos_tecnicos", []),
              "transcripcion": "PENDIENTE: no incluye voz ni prueba del modelo",
              "nota": "Prueba sintética técnica. Revisar visual/audio y material real antes de editar/publicar."}
    (test / "resultado.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(result, indent=2, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["check", "install", "smoke"], nargs="?", default="check")
    parser.add_argument("--profile", choices=["basic", "full"], default="full")
    parser.add_argument("--with-transcription", action="store_true")
    parser.add_argument("--approve-install", action="store_true")
    parser.add_argument("--use-current-python", action="store_true", help="Solo diagnóstico/prueba con intérprete ya preparado (no instala).")
    args = parser.parse_args()
    if args.command == "check":
        print(json.dumps(diagnosis(args), indent=2, ensure_ascii=False))
    elif args.command == "install":
        try:
            install(args)
        except (OSError, subprocess.CalledProcessError, KeyError, ValueError) as exc:
            print("BLOQUEADO: instalación incompleta. Revisar el error y repetir check:", exc, file=sys.stderr)
            sys.exit(1)
    else:
        try:
            smoke(args)
        except (AssertionError, OSError, subprocess.CalledProcessError, KeyError, ValueError) as exc:
            print("BLOQUEADO: prueba de render no superada:", exc, file=sys.stderr)
            sys.exit(1)


if __name__ == "__main__":
    main()
