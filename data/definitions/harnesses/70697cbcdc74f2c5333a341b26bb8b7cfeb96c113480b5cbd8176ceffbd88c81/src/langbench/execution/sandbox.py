# @feature execution
# @spec docs/features/execution.md
# @entrypoint DockerSandbox
"""Only public specimen files cross into disposable, networkless containers."""

import os
import selectors
import subprocess
import tempfile
import time
import uuid
from pathlib import Path
from typing import Literal

from langbench.catalog.models import Record


class CommandResult(Record):
    status: Literal["exited", "timeout", "output_limit"]
    exit_code: int | None
    stdout: str
    stderr: str
    seconds: float


class DockerSandbox:
    def __init__(self, image: str, output_limit: int = 131072) -> None:
        if not 1 <= output_limit <= 1048576:
            raise ValueError("output_limit must be between1 and1048576 bytes")
        self.output_limit = output_limit
        try:
            inspected = subprocess.run(
                ["docker", "image", "inspect", "--format", "{{.Id}}", image],
                capture_output=True,
                text=True,
                timeout=15,
                check=False,
            )
        except (OSError, subprocess.SubprocessError) as error:
            raise RuntimeError(f"Docker runtime unavailable ({type(error).__name__})") from None
        if inspected.returncode != 0:
            raise RuntimeError(f"Docker runtime unavailable: {inspected.stderr.strip()}")
        self.image = inspected.stdout.strip()
        if not self.image.startswith("sha256:"):
            raise RuntimeError("Docker did not return an immutable image ID")

    def run(
        self,
        workspace: Path,
        command: str,
        stdin: str = "",
        timeout: float = 20,
    ) -> CommandResult:
        name = "langbench-" + uuid.uuid4().hex
        started = time.monotonic()
        buffers: dict[str, bytearray] = {"stdout": bytearray(), "stderr": bytearray()}
        status: Literal["exited", "timeout", "output_limit"] = "exited"
        argv = [
            "docker",
            "run",
            "--rm",
            "--name",
            name,
            "--network=none",
            "--read-only",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges",
            "--pids-limit=128",
            "--memory=768m",
            "--memory-swap=768m",
            "--cpus=1",
            "--ulimit",
            "fsize=16777216:16777216",
            "--log-driver=none",
            "--user",
            f"{os.getuid()}:{os.getgid()}",
            "--tmpfs",
            "/tmp:rw,nosuid,size=64m",
            "--mount",
            f"type=bind,src={workspace.resolve()},dst=/work",
            "-i",
            self.image,
            "/bin/sh",
            "-c",
            command,
        ]
        with tempfile.TemporaryFile() as input_file, selectors.DefaultSelector() as selector:
            input_file.write(stdin.encode())
            input_file.seek(0)
            process = subprocess.Popen(
                argv,
                stdin=input_file,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            assert process.stdout is not None and process.stderr is not None
            selector.register(process.stdout, selectors.EVENT_READ, "stdout")
            selector.register(process.stderr, selectors.EVENT_READ, "stderr")
            try:
                while selector.get_map():
                    if time.monotonic() - started >= timeout:
                        status = "timeout"
                        break
                    for key, _ in selector.select(timeout=0.05):
                        chunk = os.read(key.fd, 16384)
                        if not chunk:
                            selector.unregister(key.fileobj)
                            continue
                        buffer = buffers[str(key.data)]
                        remaining = self.output_limit - sum(
                            len(value) for value in buffers.values()
                        )
                        buffer.extend(chunk[:remaining])
                        if len(chunk) > remaining:
                            status = "output_limit"
                            break
                    if status != "exited":
                        break
            finally:
                if process.poll() is None:
                    if status == "exited":
                        try:
                            process.wait(timeout=1)
                        except subprocess.TimeoutExpired:
                            status = "timeout"
                            process.kill()
                    else:
                        process.kill()
                process.wait(timeout=5)
                process.stdout.close()
                process.stderr.close()
                # Release attach-pipe backpressure before asking Docker to remove the container.
                # Removal also kills background children after the CLI has disconnected.
                try:
                    subprocess.run(
                        ["docker", "rm", "-f", name],
                        capture_output=True,
                        timeout=15,
                        check=False,
                    )
                except subprocess.SubprocessError:
                    raise RuntimeError(f"Docker cleanup failed for container {name}") from None
        if process.returncode == 125:
            raise RuntimeError(
                f"Docker infrastructure error: {buffers['stderr'].decode(errors='replace')}"
            )
        return CommandResult(
            status=status,
            exit_code=process.returncode if status == "exited" else None,
            stdout=buffers["stdout"].decode(errors="replace"),
            stderr=buffers["stderr"].decode(errors="replace"),
            seconds=time.monotonic() - started,
        )
