import unittest
from unittest.mock import patch, mock_open, MagicMock
import os
import sys

# Add the parent directory to the path to import main and functions
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from functions.run_python_file import run_python_file
from functions.get_file_content import get_file_content
from functions.get_files_info import get_files_info
from functions.write_file import write_file

class TestFunctions(unittest.TestCase):

    # Test cases for run_python_file
    @patch('subprocess.run')
    def test_run_python_file_success(self, mock_subprocess_run):
        mock_subprocess_run.return_value = MagicMock(stdout="Hello from script", stderr="", returncode=0)
        result = run_python_file("calculator", "test_script.py")
        self.assertIn("STDOUT:Hello from script", result)
        self.assertIn("STDERR:No error produced.", result)

    @patch('subprocess.run')
    def test_run_python_file_not_found(self, mock_subprocess_run):
        mock_subprocess_run.side_effect = FileNotFoundError
        result = run_python_file("calculator", "non_existent_script.py")
        self.assertIn("Error: File \"non_existent_script.py\" not found.", result)

    def test_run_python_file_not_python(self):
        result = run_python_file("calculator", "test_file.txt")
        self.assertIn("Error: \"test_file.txt\" is not a Python file.", result)

    def test_run_python_file_outside_working_directory(self):
        result = run_python_file("calculator", "../outside.py")
        self.assertIn("Error: Cannot execute \"../outside.py\" as it is outside the permitted working directory", result)


    # Test cases for get_file_content
    @patch('builtins.open', new_callable=mock_open, read_data="file content")
    @patch('os.path.join', return_value="mock_path/test_file.txt")
    def test_get_file_content_success(self, mock_join, mock_open):
        result = get_file_content("calculator", "test_file.txt")
        self.assertEqual(result, "file content")
        mock_open.assert_called_once_with("mock_path/test_file.txt", "r")

    @patch('builtins.open', new_callable=mock_open)
    @patch('os.path.join', return_value="mock_path/long_file.txt")
    def test_get_file_content_truncation(self, mock_join, mock_open):
        long_content = "a" * 10000 + "b" * 100
        mock_open.return_value.read.return_value = long_content[:10000]
        with patch('functions.get_file_content.MAX_CHARS', 10000): # Mock MAX_CHARS specifically for this test
            result = get_file_content("calculator", "long_file.txt")
            self.assertEqual(result, "a" * 10000 + "[...File \"long_file.txt\" truncated at 10000 characters]")

    @patch('builtins.open', side_effect=FileNotFoundError)
    @patch('os.path.join', return_value="mock_path/non_existent.txt")
    def test_get_file_content_not_found(self, mock_join, mock_open):
        result = get_file_content("calculator", "non_existent.txt")
        self.assertIn("Error: File not found or is not a regular file: \"non_existent.txt\"", result)

    def test_get_file_content_outside_working_directory(self):
        result = get_file_content("calculator", "../outside.txt")
        self.assertIn("Error: Cannot read \"../outside.txt\" as it is outside the permitted working directory", result)


    # Test cases for get_files_info
    @patch('os.path.isdir', return_value=True)
    @patch('os.path.abspath', side_effect=lambda x: x) # Mock abspath to return the input path
    @patch('os.path.join', side_effect=lambda *args: '/'.join(args)) # Mock join for consistent pathing
    @patch('os.scandir')
    def test_get_files_info_success(self, mock_scandir, mock_join, mock_abspath, mock_isdir):
        mock_entry1 = MagicMock(name="file1.txt", is_dir=lambda: False)
        mock_entry1.name = "file1.txt" # Explicitly set the name attribute
        mock_entry1.stat.return_value.st_size = 100
        mock_entry2 = MagicMock(name="dir1", is_dir=lambda: True)
        mock_entry2.name = "dir1" # Explicitly set the name attribute
        mock_entry2.stat.return_value.st_size = 4096
        mock_scandir.return_value = [mock_entry1, mock_entry2]

        result = get_files_info("test_dir")
        self.assertIn("test_dir", result)
        self.assertIn("- file1.txt: file_size=100 bytes, is_dir=False\n- dir1: file_size=4096 bytes, is_dir=True", result)

    @patch('os.path.isdir', return_value=False)
    @patch('os.path.abspath', side_effect=lambda x: x)
    @patch('os.path.join', side_effect=lambda *args: '/'.join(args))
    def test_get_files_info_not_a_directory(self, mock_join, mock_abspath, mock_isdir):
        result = get_files_info("not_a_dir")
        self.assertIn("Error: \"not_a_dir\" is not a directory", result)

    def test_get_files_info_outside_working_directory(self):
        result = get_files_info("../outside_dir")
        self.assertIn("Error: Cannot list \"../outside_dir\" as it is outside the permitted working directory", result)


    # Test cases for write_file
    @patch('builtins.open', new_callable=mock_open)
    @patch('os.path.join', return_value="mock_path/test_output.txt")
    def test_write_file_success(self, mock_join, mock_open):
        content = "hello world"
        result = write_file("calculator", "test_output.txt", content)
        mock_open.assert_called_once_with("mock_path/test_output.txt", "w")
        mock_open.return_value.write.assert_called_once_with(content)
        self.assertIn("Successfully wrote to \"test_output.txt\" (" + str(len(content)) + " characters written)", result)

    def test_write_file_outside_working_directory(self):
        result = write_file("calculator", "../outside.txt", "content")
        self.assertIn("Error: Cannot write to \"../outside.txt\" as it is outside the permitted working directory", result)

if __name__ == '__main__':
    unittest.main()
