from __future__ import annotations

import fnmatch
from pathlib import Path
from typing import List

import paramiko

from app.models import SFTPConfig


class SFTPClient:
    def __init__(self, config: SFTPConfig) -> None:
        self.config = config

    def download_files(self, local_dir: str) -> List[Path]:
        Path(local_dir).mkdir(parents=True, exist_ok=True)
        transport = paramiko.Transport((self.config.host, self.config.port))
        if self.config.private_key_path:
            key = paramiko.RSAKey.from_private_key_file(self.config.private_key_path, password=self.config.private_key_passphrase)
            transport.connect(username=self.config.username, pkey=key)
        else:
            transport.connect(username=self.config.username, password=self.config.password)

        sftp = paramiko.SFTPClient.from_transport(transport)
        files = []
        try:
            for name in sftp.listdir(self.config.remote_path):
                if not fnmatch.fnmatch(name, self.config.file_pattern):
                    continue
                if Path(name).suffix.lower() not in {".xml", ".txt", ".csv"}:
                    continue
                remote_file = f"{self.config.remote_path.rstrip('/')}/{name}"
                local_file = Path(local_dir) / name
                sftp.get(remote_file, str(local_file))
                files.append(local_file)
        finally:
            sftp.close()
            transport.close()
        return files
