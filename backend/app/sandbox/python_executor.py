import subprocess
import tempfile
from pathlib import Path

from app.core.config import get_settings


def execute_python(code: str, input_json: str = "[]", timeout_seconds: int | None = None) -> dict[str, str | bool]:
    settings = get_settings()
    timeout = timeout_seconds or settings.python_timeout_seconds
    mode = settings.python_sandbox_mode.lower()

    result: dict[str, str | bool] = {
        "success": False,
        "stdout": "",
        "stderr": "",
        "sandbox": mode,
    }
    if mode != "docker":
        result["stderr"] = f"Unsupported python sandbox mode: {mode}"
        return result
    # check if docker is usebale
    try:
        docker_check = subprocess.run(
            ["docker", "--version"],
            capture_output=True,
            text=True,
            timeout=3,
            check=False,
        )
        if docker_check.returncode == 0:
            docker_available = True
        else:
            docker_available = False
    except Exception:
        docker_available = False

    if docker_available == False:
        result["stderr"] = (
            "Docker is required for sandbox execution but is not available."
        )
        return result
    with tempfile.TemporaryDirectory(prefix="data_agent_python_") as tmp_dir:
        work_dir = Path(tmp_dir)
        (work_dir / "script.py").write_text(code, encoding="utf-8")
        (work_dir / "input.json").write_text(input_json, encoding="utf-8")

        command = [
            "docker",
            "run",
            "--rm",
            "-i",
            "--network",
            "none",
            "--cpus",
            "1",
            "--memory",
            settings.python_docker_memory_limit,
            "--pids-limit",
            "128",
            "--security-opt",
            "no-new-privileges",
            "-v",
            f"{work_dir.absolute()}:/work:ro",
            "-w",
            "/work",

            ## The local script.py file in /tmp/data_agent_python_ can be accessed within the container
            # via /work/script.py; “ro” indicates that the container cannot modify these
            # files through this mount.

            settings.python_docker_image,
            "python",
            "/work/script.py",
        ]

        try:
            completed = subprocess.run(
                command,
                input=input_json,
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
            )
        except subprocess.TimeoutExpired:
            result["stderr"] = f"Execution timed out after {timeout} seconds."
            return result
        except Exception as exc:
            result["stderr"] = str(exc)
            return result
    result.update(
        success=True if completed.returncode == 0 else False,
        stdout=completed.stdout,
        stderr=completed.stderr,
    )
    return result
