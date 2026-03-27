#!/usr/bin/env python
# -*- coding: utf-8 -*-
# File:                ampel-hu-astro/ampel/contrib/hu/alert/load/AvroCollectionLoader.py
# License:             BSD-3-Clause
# Author:              jno
# Date:                27.03.2016
# Last Modified Date:  27.03.2026
# Last Modified By:    jno

import os
import glob
from typing import Iterator
from fastavro import reader

from ampel.abstract.AbsAlertLoader import AbsAlertLoader


class AvroCollectionLoader(AbsAlertLoader):
    """
    Load alerts from a set of avro files in a directory,
    yielding alerts one by one.
    """

    folder: str
    extension: str = "avro"

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._files: list[str] = []
        self._file_iter: Iterator[str] | None = None
        self._current_reader: Iterator[dict] | None = None

    def set_extension(self, extension: str) -> None:
        self.extension = extension

    def set_folder(self, arg: str) -> None:
        self.folder = arg
        self.logger.debug("Target incoming folder: " + self.folder)

    def add_files(self, arg: str):
        self._files.append(arg)
        self.logger.debug(f"Added file: {arg}")

    def build_file_list(self) -> None:
        self.logger.debug("Building internal file list")

        self._files = sorted(
            glob.glob(os.path.join(self.folder, f"*.{self.extension}")),
            key=os.path.getmtime
        )

        self._file_iter = iter(self._files)

    def _open_next_file(self) -> None:
        """Open next file and create a reader"""
        if self._file_iter is None:
            self.build_file_list()

        fpath = next(self._file_iter, None)
        if fpath is None:
            raise StopIteration

        if self.logger.verbose > 1:
            self.logger.debug("Loading " + fpath)

        f = open(fpath, "rb")
        self._current_reader = reader(f)

    def __iter__(self):
        return self

    def __next__(self) -> dict:
        while True:
            if self._current_reader is None:
                self._open_next_file()

            try:
                return next(self._current_reader)
            except StopIteration:
                # move to next file
                self._current_reader = None

