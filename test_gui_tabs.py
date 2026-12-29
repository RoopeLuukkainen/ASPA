"""Run with python -m unittest test_gui_tabs on a Tk display.

Keep this module outside tests/ so it is not included in the analyser inputs.
"""

import copy
import tempfile
import unittest
from pathlib import Path

try:
    import tkinter as tk
except ImportError:
    raise unittest.SkipTest("Tkinter is not installed")

from src import utils_lib
from src.GUI import GUICLASS
from src.config import config
from src.view_lib import AnalysePage, HelpPage, ResultPage


class AnalysisTabsTest(unittest.TestCase):
    def open_gui(self, language):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        settings = copy.deepcopy(config.DEFAULT_SETTINGS)
        settings.update(language=language, result_dir=directory.name)
        utils_lib.add_fixed_settings(settings)
        try:
            gui = GUICLASS(settings=settings)
        except tk.TclError as error:
            if "display" in str(error).lower():
                self.skipTest(str(error))
            raise
        self.addCleanup(gui.destroy)
        return gui

    def test_analysis_and_tab_changes_keep_files_selections_and_results(self):
        gui = self.open_gui("ENG")
        frame = gui.main_frame
        options = frame.get_page(AnalysePage)
        results = frame.get_page(ResultPage)
        self.assertEqual(frame.notebook.select(), str(options))

        path = Path(gui.settings["result_dir"]) / "example.py"
        path.write_text('print("Hello")\n', encoding="utf-8")
        options.file_panel.add_file(str(path))
        options.check_panel.check(["basic"])
        options.analyse(gui.analyse_wrapper)
        self.assertEqual(frame.notebook.select(), str(results))
        text = results.result_textbox.get("1.0", "end")
        self.assertIn(path.name, text)

        frame.notebook.select(options)
        self.assertEqual(options.file_panel.get_filepath_list(), {str(path)})
        selections = options.check_panel.get_selections()
        self.assertEqual(selections["function"].get(), 0)
        self.assertEqual(selections["basic"].get(), 1)
        frame.notebook.select(results)
        self.assertEqual(results.result_textbox.get("1.0", "end"), text)

    def test_finnish_tabs_and_navigation_from_help(self):
        gui = self.open_gui("FIN")
        frame = gui.main_frame
        labels = [frame.notebook.tab(tab, "text") for tab in frame.notebook.tabs()]
        self.assertEqual(labels, ["Analyysivalinnat", "Tulokset"])
        frame.show_page(HelpPage)
        gui.update_idletasks()
        self.assertTrue(frame.get_page(HelpPage).winfo_ismapped())
        frame.show_page(ResultPage)
        gui.update_idletasks()
        self.assertFalse(frame.get_page(HelpPage).winfo_ismapped())
        results = frame.get_page(ResultPage)
        self.assertEqual(frame.notebook.select(), str(results))
