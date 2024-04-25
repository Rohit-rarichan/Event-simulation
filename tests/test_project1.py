import unittest
import file_reader
import alerts
import project1
import shutil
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
        self.assertEqual(List, sorted_list)

    def test_sort_list(self):
        List = ['5', '8', '2', '4', '9']
        List = file_reader.list_sorter(List)
        sorted_list = ['2','4','5','8','9']
        self.assertEqual(List, sorted_list)
    def test_sort_list_of_alerts_and_cancels_with_all_different_times(self):
        file_read = file_reader.FileParsing('path')
        file_read.alerts_and_cancellations= ['ALERT 1 OhNo 5000', 'ALERT 2 Hello 1000', 'CANCEL 1 OhNo 6000', 'CANCEL 2 Hello 7000']
        sorted_list = file_read.sort_list_of_alerts_cancels()
        test_list = ['ALERT 2 Hello 1000', 'ALERT 1 OhNo 5000','CANCEL 1 OhNo 6000', 'CANCEL 2 Hello 7000']
        self.assertEqual(sorted_list, test_list)

    def test_sort_list_of_alerts_and_cancels_with_repeated_times(self):
        file_read = file_reader.FileParsing('path')
        file_read.alerts_and_cancellations = ['CANCEL 1 OhNo 6000', 'ALERT 2 Hello 6000', 'CANCEL 3 Bye 4000', 'ALERT 4 Boo 7000']
        sorted_list = file_read.sort_list_of_alerts_cancels()
        test_list = ['CANCEL 3 Bye 4000','CANCEL 1 OhNo 6000', 'ALERT 2 Hello 6000', 'ALERT 4 Boo 7000']
        self.assertEqual(sorted_list,test_list)

class TestProject1Alerts(unittest.TestCase):
    def test_propagation_initialization(self):
        device = alerts.Propagation('1', {2: 750}, {4:1000})
        self.assertEqual(device.device_id, '1')
    def test_propagation_sent_alert_creates_event(self):
        device = alerts.Propagation('1', {2: 750}, {4: 1000})
        test_events_list = [('SENT ALERT', '1', 2, 'Trouble', 0)]
        self.assertEqual(device.sent_alert("Trouble", 0), test_events_list)
    def test_propagation_sent_alert_does_not_create_event_if_canceled(self):
        device = alerts.Propagation('1', {2: 750}, {4: 1000})
        device.cancellations_alerts = [('Trouble')]
        test_events_list = []
        self.assertEqual(device.sent_alert("Trouble", 0), test_events_list)
    def test_propagation_receive_alert_creates_event(self):
        device = alerts.Propagation('2', {3: 1250}, {4: 750})
        test_event = ("RECEIVED ALERT", 4, '2', 'Trouble', 750)
        self.assertEqual(device.receive_alert(4,0,"Trouble"), test_event)

    def test_propagation_sent_cancellations_does_not_create_event_if_canceled(self):
        device = alerts.Propagation('1', {2: 750}, {4: 1000})
        device.cancellations_alerts = [('Trouble')]
        test_events_list = []
        self.assertEqual(device.sent_cancellation("Trouble", 0), test_events_list)
    def test_propagation_sent_cancellations_creates_event(self):
        device = alerts.Propagation('1', {2: 750}, {4: 1000})
        device.cancel_alerts = [('Random')]
        test_events_list = [('SENT CANCELLATION', '1', 2, 'Trouble', 0)]
        self.assertEqual(device.sent_cancellation("Trouble", 0), test_events_list)
    def test_propagation_receive_cancellations_creates_event(self):
        device = alerts.Propagation('2', {3: 1250}, {1: 750})
        test_event = ("RECEIVED CANCELLATION", 1, '2', 'Trouble', 750)
        self.assertEqual(device.receive_cancellation(1, 0, "Trouble"), test_event)

    def test_propagation_receive_cancellation_adds_pending_cancels(self):
        device = alerts.Propagation('2', {3: 1250}, {1: 750})
        test_event = ("RECEIVED CANCELLATION", 1, '2', 'Trouble', 750)
        device.pending_cancels.append('Hello')
        device.receive_cancellation(1, 200, "Trouble")
        self.assertEqual(device.cancellations_alerts, ['Hello'])

    def test_propagation_sent_cancellations_adds_pending_cancels(self):
        device = alerts.Propagation('1', {2: 1750}, {3: 1000})
        device.cancellations_alerts = [('Random')]
        device.pending_cancels.append('Hello')
        device.sent_cancellation("Trouble", 200)
        self.assertEqual(device.cancellations_alerts, ['Random', 'Hello'])

    def test_propagation_sent_alert_adds_pending_cancels(self):
        device = alerts.Propagation('1', {3: 1750}, {4: 100})
        device.pending_cancels.append('Hello')
        device.sent_alert("Trouble", 400)
        self.assertEqual(device.cancellations_alerts, ['Hello'])

class TestProject1EventHandler(unittest.TestCase):
    def setUp(self):
        self.test_directory = tempfile.mkdtemp()
        file = open(path.join(self.test_directory, 'sample.txt'), 'w')
        file.write('#This is a sample file\n')
        file.write('\n')
        file.write('LENGTH 9999\n')
        lines = ['DEVICE 1\n', 'DEVICE 2\n', 'DEVICE 3\n', 'DEVICE 4\n']
        file.writelines(lines)
        lines = ['PROPAGATE 1 2 750\n', 'PROPAGATE 2 3 1250\n', 'PROPAGATE 3 4 500\n', 'PROPAGATE 4 1 1000\n']
        file.writelines(lines)
        lines = ['ALERT 1 Trouble 0\n', 'CANCEL 1 Trouble 2200\n', 'ALERT 3 Fun 9999\n']
        file.writelines(lines)
        file.close()
    def tearDown(self):
        shutil.rmtree(self.test_directory)
    def test_simulation_events_initialized_devices(self):
        path = Path(self.test_directory+'/'+'sample.txt')
        simulator =  project1.SimulationEvents(path)
        device_ids = ['1','2','3','4']
        self.assertEqual(simulator.device_ids, device_ids)
    def test_simulation_events_initialized_sim_length(self):
        path = Path(self.test_directory+'/'+'sample.txt')
        simulator =  project1.SimulationEvents(path)
        sim_length = 9999
        self.assertEqual(simulator.simulation_length, sim_length)
    def test_simulation_events_initialized_events_list(self):
        path = Path(self.test_directory+'/'+'sample.txt')
        simulator =  project1.SimulationEvents(path)
        events_list = [('ALERT', '1', 'none', 'Trouble', 0),('CANCEL', '1', 'none', 'Trouble', 2200),('ALERT', '3', 'none', 'Fun', 9999)]
        self.assertEqual(simulator.events_list, events_list)
    def test_simulation_events_works_for_wrong_file_path(self):
        path = Path('wrongpath')
        with contextlib.redirect_stdout(io.StringIO()) as output:
            simulator =  project1.SimulationEvents(path)
        self.assertEqual(output.getvalue(), 'FILE NOT FOUND\n')
    def test_simulation_works_for_alert_event(self):
        path = Path(self.test_directory+'/'+'sample.txt')
        simulator =  project1.SimulationEvents(path)
        with contextlib.redirect_stdout(io.StringIO()) as output:
            simulator.simulation()
        self.assertEqual(output.getvalue(), '@0: #1 SENT ALERT TO #2: Trouble\n')
    def test_simulation_works_for_sent_alert_event(self):
        path = Path(self.test_directory+'/'+'sample.txt')
        simulator =  project1.SimulationEvents(path)
        with contextlib.redirect_stdout(io.StringIO()) as dont_print:
            simulator.simulation()
        with contextlib.redirect_stdout(io.StringIO()) as output:
            simulator.simulation()
        self.assertEqual(output.getvalue(), '@750: #2 RECEIVED ALERT FROM #1: Trouble\n')

    def test_simulation_works_for_received_alert_event(self):
        path = Path(self.test_directory+'/'+'sample.txt')
        simulator =  project1.SimulationEvents(path)
        with contextlib.redirect_stdout(io.StringIO()) as dont_print:
            for i in range(2):
                simulator.simulation()
        with contextlib.redirect_stdout(io.StringIO()) as output:
            simulator.simulation()
        self.assertEqual(output.getvalue(), '@750: #2 SENT ALERT TO #3: Trouble\n')
    def test_simulation_works_for_cancel_event(self):
        path = Path(self.test_directory+'/'+'sample.txt')
        simulator =  project1.SimulationEvents(path)
        with contextlib.redirect_stdout(io.StringIO()) as dont_print:
            for i in range(6):
                simulator.simulation()
        with contextlib.redirect_stdout(io.StringIO()) as output:
            simulator.simulation()
        self.assertEqual(output.getvalue(), '@2200: #1 SENT CANCELLATION TO #2: Trouble\n')

    def test_simulation_works_for_sent_cancel_event(self):
        path = Path(self.test_directory+'/'+'sample.txt')
        simulator =  project1.SimulationEvents(path)
        with contextlib.redirect_stdout(io.StringIO()) as dont_print:
            for i in range(9):
               simulator.simulation()
        with contextlib.redirect_stdout(io.StringIO()) as output:
            simulator.simulation()
        self.assertEqual(output.getvalue(), '@2950: #2 RECEIVED CANCELLATION FROM #1: Trouble\n')
    def test_simulation_works_for_received_cancel_event(self):
        path = Path(self.test_directory+'/'+'sample.txt')
        simulator =  project1.SimulationEvents(path)
        with contextlib.redirect_stdout(io.StringIO()) as dont_print:
            for i in range(10):
                simulator.simulation()
        with contextlib.redirect_stdout(io.StringIO()) as output:
            simulator.simulation()
        self.assertEqual(output.getvalue(), '@2950: #2 SENT CANCELLATION TO #3: Trouble\n')
    def test_simulation_works_for_after_received_cancel_event(self):
        path = Path(self.test_directory+'/'+'sample.txt')
        simulator =  project1.SimulationEvents(path)
        with contextlib.redirect_stdout(io.StringIO()) as dont_print:
            for i in range(12):
                simulator.simulation()
        with contextlib.redirect_stdout(io.StringIO()) as output:
            simulator.simulation()
        self.assertEqual(output.getvalue(), '@4200: #3 RECEIVED CANCELLATION FROM #2: Trouble\n')
    def test_simulation_works_for_event_after_time(self):
        path = Path(self.test_directory+'/'+'sample.txt')
        simulator =  project1.SimulationEvents(path)
        with contextlib.redirect_stdout(io.StringIO()) as dont_print:
            for i in range(18):
                simulator.simulation()
        self.assertEqual(simulator.events_list, [('ALERT', '3', 'none', 'Fun', 9999)])
    def test_simulation_works_for_no_events(self):
        path = Path(self.test_directory+'/'+'sample.txt')
        simulator =  project1.SimulationEvents(path)
        simulator.events_list = []
        self.assertEqual(simulator.print_event(), None)

    def test_path_of_input_file_is_returned(self):
        project1.input = lambda: Path(self.test_directory+'/'+'sample.txt')
        output = project1._read_input_file_path()
        assert output == Path(Path(self.test_directory+'/'+'sample.txt'))


