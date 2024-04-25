import unittest
import file_reader
import alerts
import project1
import contextlib
import io
from pathlib import Path
import tempfile
from os import path

class TestProject1FileReader(unittest.TestCase):
    def test_sort_list_with_empty_list(self):
        List = []
        List = file_reader.list_sorter(List)
        sorted_list = []
        self.assertEqual(list, sorted_list)



