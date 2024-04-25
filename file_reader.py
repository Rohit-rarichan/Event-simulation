from pathlib import Path

def list_sorter(List_unsorted : list):
    List_sorted = []
    list_of_times = []
    for item in List_unsorted:
        msg_time = int(item.split(" ")[-1])
        list_of_times.append(msg_time)
    list_of_times = set(list_of_times)
    list_of_times = list(list_of_times)
    list_of_times.sort()
    for time in list_of_times:
        for item in List_unsorted:
            alert_time = int(item.split(" ")[-1])
            if alert_time == time:
                List_sorted.append(item)
    return List_sorted

class FileParsing:
    def __init__(self, path):
        self.path = path
        self.devices = []
        self.propagation_set = []
        self.alerts_and_cancellations = []
        self.simulation_length = 0
    def reading_simulation_input(self):
        f_read = open(self.path, 'r')
        for line in f_read:
            line = line.strip().split(' ')
            if line[0] == "LENGTH":
                self.simulation_length = int(line[1])
            elif line[0] == "DEVICE":
                self.devices.append(line[1])
            elif line[0] == "PROPAGATE":
                self.propagation_set.append(line)
            elif line[0] == "ALERT":
                self.alerts_and_cancellations.append(line)
            elif line[0] == "CANCEL":
                self.alerts_and_cancellations.append(line)
            elif line[0] == "#":
                pass
            else:
                pass

    def sort_list_of_alerts_cancels(self):
        self.alerts_and_cancellations = list_sorter(self.alerts_and_cancellations)
        return self.alerts_and_cancellations