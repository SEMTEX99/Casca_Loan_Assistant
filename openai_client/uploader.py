import os
import hashlib
from typing import List
from openai import OpenAI
from app_utils.progress import progress, progress_task
from app_utils import logger


MAX_MB = 50
ALLOWED_EXTS = [".pdf", ".docx", ".doc", ".txt", ".md", ".xlsx", ".csv", ".html"]


def is_hidden(path: str) -> bool:
    name = os.path.basename(path)
    return name.startswith(".") or name.startswith("~") or name.startswith("__MACOSX")


def sha256_of_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


class VectorStoreUploader:
    def __init__(self, vector_store_id: str, api_key: str):
        self.client = OpenAI(api_key=api_key)
        self.vector_store_id = vector_store_id

    def upload_local_folder(self, folder_path: str, exts: List[str] = None):
        exts = exts or ALLOWED_EXTS
        candidates: List[str] = []

        for root, _, files in os.walk(folder_path):
            for fname in files:
                full = os.path.join(root, fname)
                if is_hidden(full):
                    continue
                if not any(fname.lower().endswith(e) for e in exts):
                    continue
                try:
                    size = os.path.getsize(full)
                except OSError:
                    continue
                if size > MAX_MB * 1024 * 1024:
                    logger.warn(f"skip (> {MAX_MB}MB): {full}")
                    continue
                candidates.append(full)

        if not candidates:
            logger.info(f"No eligible files found in: {folder_path}")
            return

        logger.info(f"Scanning {len(candidates)} files for duplicates…")
        to_upload: List[str] = []
        seen_hashes = set()
        for path in progress(candidates, desc="Hashing", unit="file"):
            try:
                fhash = sha256_of_file(path)
            except Exception as e:
                logger.warn(f"hash error, skipping {path}: {e}")
                continue
            if fhash in seen_hashes:
                logger.info(f"duplicate (hash), skip: {path}")
                continue
            seen_hashes.add(fhash)
            to_upload.append(path)

        if not to_upload:
            logger.info("Nothing new to upload (all duplicates).")
            return

        logger.info(f"Uploading {len(to_upload)} file(s) to vector store {self.vector_store_id}…")
        file_ids: List[str] = []
        with progress_task(total=len(to_upload), desc="Uploading", unit="file", leave=False) as pbar:
            for p in to_upload:
                try:
                    with open(p, "rb") as fh:
                        f = self.client.files.create(file=fh, purpose="assistants")
                    file_ids.append(f.id)
                    logger.info(f"queued: {os.path.basename(p)} -> {f.id}")
                except Exception as e:
                    logger.err(f"failed {p}: {e}")
                finally:
                    pbar.update(1)

        if file_ids:
            self.client.vector_stores.file_batches.create(
                vector_store_id=self.vector_store_id,
                file_ids=file_ids,
            )
            logger.info(f"uploaded {len(file_ids)} file(s) to vector store {self.vector_store_id}")

