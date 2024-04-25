import unittest
import file_reader
import alerts
import project1
import contextlib
import io
from pathlib import Path
import tempfile
from os import path

class TestProject1Sorting(unittest.TestCase):
    def test_sort_list_with_empty_list(self):
        List = []
        List = file_reader.list_sorter(List)
        sorted_list = []
        self.assertEqual(list, sorted_list)

    def test_sort_list(self):
        List = ['5', '8', '2', '4', '9']
        List = file_reader.list_sorter(list)
        sorted_list = ['2','4','5','8','9']
        self.assertEqual(List, sorted_list)
    def test_sort_list_of_alerts_and_cancels_with_all_different_times(self):
        file_read = file_reader.FileParsing('path')
        file_read.list_of_alerts_and_cancels = ['ALERT 1 OhNo 5000', 'ALERT 2 Hello 1000', 'CANCEL 1 OhNo 6000', 'CANCEL 2 Hello 7000']
        sorted_list = file_read.sort_list_of_alerts_cancels()
        test_list = ['ALERT 2 Hello 1000', 'ALERT 1 OhNo 5000','CANCEL 1 OhNo 6000', 'CANCEL 2 Hello 7000']
        self.assertEqual(sorted_list, test_list)

    def test_sort_list_of_alerts_and_cancels_with_repeated_times(self):
        file_read = file_reader.FileParsing('path')
        file_read.list_of_alerts_and_cancels = ['CANCEL 1 OhNo 6000', 'ALERT 2 Hello 6000', 'CANCEL 3 Bye 4000', 'ALERT 4 Boo 7000']
        sorted_list = file_read.sort_list_of_alerts_cancels()
        test_list = ['CANCEL 3 Bye 4000','CANCEL 1 OhNo 6000', 'ALERT 2 Hello 6000', 'ALERT 4 Boo 7000']
        self.assertEqual(sorted_list,test_list)


