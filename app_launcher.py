import os
import sys
import json
import threading
import webbrowser
import traceback
import urllib.request
from pathlib import Path

APP_HOST = "127.0.0.1"
APP_PORT = "8000"
APP_URL = f"http://{APP_HOST}:{APP_PORT}/"


def application_directory():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def data_directory():
    if not getattr(sys, "frozen", False):
        return application_directory()
    local_app_data = os.environ.get("LOCALAPPDATA")
    if not local_app_data:
        raise RuntimeError("Le dossier AppData local de Windows est introuvable.")
    directory = Path(local_app_data) / "Gestion Primaire"
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def bundle_directory():
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return application_directory()


def configure_django(code_dir, data_dir):
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    os.environ["GP_APP_DIR"] = str(data_dir)
    if getattr(sys, "frozen", False):
        os.environ["GP_PORTABLE"] = "1"
    os.chdir(data_dir)
    sys.path.insert(0, str(code_dir))
    sys.path.insert(0, str(bundle_directory()))


def configure_logging(data_dir):
    log_file = data_dir / "GestionPrimaire.log"
    if getattr(sys, "frozen", False):
        output = open(log_file, "a", encoding="utf-8", buffering=1)
        if sys.stdout is None:
            sys.stdout = output
        if sys.stderr is None:
            sys.stderr = output
    return log_file


def create_or_update_admin(admin_file):
    with open(admin_file, "r", encoding="utf-8") as handle:
        data = json.load(handle)

    username = str(data["username"]).strip()
    email = str(data.get("email", "")).strip()
    password = str(data["password"])
    if not username or not password:
        raise ValueError("Le nom d'utilisateur et le mot de passe sont obligatoires.")

    import django
    django.setup()
    from django.core.management import call_command
    from django.contrib.auth import get_user_model

    call_command("migrate", interactive=False, verbosity=1)
    User = get_user_model()
    user, created = User.objects.get_or_create(
        username=username,
        defaults={"email": email, "is_staff": True, "is_superuser": True},
    )
    user.email = email
    user.is_staff = True
    user.is_superuser = True
    user.is_active = True
    user.set_password(password)
    user.save()
    if not user.check_password(password) or not user.is_superuser:
        raise RuntimeError("La verification du compte administrateur a echoue.")
    print("Administrateur cree." if created else "Administrateur mis a jour.")


def open_application():
    import time
    deadline = time.monotonic() + 60
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(APP_URL, timeout=2):
                break
        except Exception:
            time.sleep(0.5)
    else:
        return

    edge_paths = [
        os.environ.get("PROGRAMFILES(X86)", ""),
        os.environ.get("PROGRAMFILES", ""),
    ]
    for program_files in edge_paths:
        if program_files:
            edge = Path(program_files) / "Microsoft" / "Edge" / "Application" / "msedge.exe"
            if edge.exists():
                try:
                    os.startfile(
                        str(edge),
                        arguments=f'--app="{APP_URL}" --window-size=1280,800 --class=GestionPrimaire',
                    )
                    return
                except OSError:
                    pass
    webbrowser.open(APP_URL)


def run_application(data_dir):
    import django
    django.setup()
    from django.core.management import call_command

    call_command("migrate", interactive=False, verbosity=1)
    threading.Thread(target=open_application, daemon=True).start()
    call_command(
        "runserver",
        f"{APP_HOST}:{APP_PORT}",
        use_reloader=False,
        insecure=True,
        verbosity=1,
    )


def main():
    code_dir = application_directory()
    data_dir = data_directory()
    configure_django(code_dir, data_dir)
    log_file = configure_logging(data_dir)

    try:
        if len(sys.argv) >= 3 and sys.argv[1] == "--create-admin":
            create_or_update_admin(sys.argv[2])
            return
        run_application(data_dir)
    except Exception as exc:
        with open(log_file, "a", encoding="utf-8") as handle:
            handle.write(traceback.format_exc())
        if getattr(sys, "frozen", False):
            try:
                import ctypes
                ctypes.windll.user32.MessageBoxW(
                    0,
                    f"{exc}\n\nConsultez GestionPrimaire.log.",
                    "Gestion Primaire",
                    0x10,
                )
            except Exception:
                pass
        raise


if __name__ == "__main__":
    main()
