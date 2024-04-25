from pathlib import Path

from alerts import Propagation
from file_reader import FileParsing

class SimulationEvents:
    def __init__(self, input_file_path: Path):
        if input_file_path.is_file():
            self.reading_file = FileParsing(input_file_path)
            self.reading_file.reading_simulation_input()
            self.device_ids = self.reading_file.devices
            self.devices = self.create_devices(self.device_ids)
            self.alerts_and_cancels = self.reading_file.alerts_and_cancellations
            self.simulation_length = int(self.reading_file.simulation_length)
            self.events_list = self.events_created()
            self.current_messages = []
            self.current_time = 0
        else:
            print("FILE NOT FOUND")

    def events_created(self):
        events_list = []
        for event in self.alerts_and_cancels:
            events_list.append((event[0], event[1], 'none', event[2], int(event[3])))
        return events_list

    def create_devices(self, device_ids: list):
        devices = {}
        for device_id in device_ids:
            propagation_set = {}
            delay = {}
            for propagation in self.reading_file.propagation_set:
                if propagation[1] == device_id:
                    propagation_set[propagation[2]] = propagation[3]
                if propagation[2] == device_id:
                    delay[propagation[1]] = int(propagation[3])
            devices[device_id] = Propagation(device_id, propagation_set, delay)
        return devices

    def simulation(self) -> None:
        self.events_list = sorted(self.events_list, key = lambda Event : event[4])
        current_event = self.events_list[0]
        self.current_time = self.events_list[0][4]
        if current_event[0] == "ALERT":
            list_of_propagations = self.devices[current_event[1]].sent_alert(current_event[3],
                                                                             self.current_time)
            for event in list_of_propagations:
                self.events_list.append(event)
        elif current_event[0] == "SENT ALERT":
            event_received = self.devices[current_event[2]].receive_alert(current_event[1],
                                                                          self.current_time,
                                                                          current_event[3])
            self.events_list.append(event_received)
        elif current_event[0] == "RECEIVED ALERT":
            list_of_propagations = self.devices[current_event[2]].sent_alert(current_event[3],
                                                                             self.current_time)
            for event in list_of_propagations:
                self.events_list.append(event)
        elif current_event[0] == "CANCEL":
            list_of_propagations = self.devices[current_event[1]].sent_cancellation(current_event[3],
                                                                              self.current_time)
            for event in list_of_propagations:
                self.events_list.append(event)
        elif current_event[0] == "SENT CANCELLATION":
            event_received = self.devices[current_event[2]].receive_cancellation(current_event[1],
                                                                           self.current_time,
                                                                           current_event[3])
            self.events_list.append(event_received)
        else:
            list_of_propagations = self.devices[current_event[2]].sent_cancellation(current_event[3],
                                                                              self.current_time)
            for event in list_of_propagations:
                self.events_list.append(event)
        self.events_list = sorted(self.events_list, key = lambda Event: event[4])
        self.events_list.remove(self.events_list[0])
        self.print_event()
    def print_event(self):
        if len(self.events_list) > 0:
            event = self.events_list[0]
            if event[4] < self.simulation_length:
                if event[0].startswith("SENT"):
                    print('@' + str(event[4]) + ': #' + event[1] + ' ' + event[0] + ' TO #' + event[
                        2] + ': ' + event[3])
                elif event[0].startswith("RECEIVED"):
                    print(
                        '@' + str(event[4]) + ': #' + event[2] + ' ' + event[0] + ' FROM #' + event[
                            1] + ': ' + event[3])


def _read_input_file_path() -> Path:
    """Reads the input file path from the standard input"""
    return Path(input())
def main() -> None:
    """Runs the simulation program in its entirety"""
    input_file_path = _read_input_file_path()
    simulation = SimulationEvents(input_file_path)
    while len(simulation.events_list) > 0 and simulation.events_list[0][4]<simulation.simulation_length:
        simulation.simulation()
    print("@"+str(simulation.simulation_length)+": END")
    


if __name__ == '__main__':
    main()
