class Propagation:
    def __init__(self, device_id: str, propagation_set: dict, delay: dict):
        self.device_id = device_id
        self.cancellations_alerts = []
        self.propagation_set = propagation_set
        self.current_list_of_propagations = []
        self.delay = delay
        self.pending_cancels = []
        self.cancel_time = 0

    def sent_alert(self, msg: str, sim_time: int):
        if sim_time > self.cancel_time:
            for cancel in self.pending_cancels:
                self.cancellations_alerts.append(cancel)
            self.pending_cancels = []
        events_list = []
        for device in self.propagation_set:
            if msg not in self.cancellations_alerts:
                event = ("SENT ALERT", self.device_id, device, msg, sim_time)
                events_list.append(event)
        return events_list

    def receive_alert(self, init_device: str, sim_time: int, msg: str):
        if sim_time > self.cancel_time:
            for cancel in self.pending_cancels:
                self.cancellations_alerts.append(cancel)
            self.pending_cancels = []
        new_time = sim_time + self.delay[init_device]
        event = ("RECEIVED ALERT", init_device, self.device_id, msg, new_time)
        return event

    def sent_cancellation(self, message: str, sim_time: int):
        if sim_time > self.cancel_time:
            for cancel in self.pending_cancels:
                self.cancellations_alerts.append(cancel)
            self.pending_cancels = []
        events_list = []
        for device in self.propagation_set:
            if message not in self.cancellations_alerts:
                event = ("SENT CANCELLATION", self.device_id, device, message, sim_time)
                events_list.append(event)
                self.cancel_time = sim_time
                self.pending_cancels.append(message)
        return events_list

    def receive_cancellation(self, init_device: str, sim_time: int, msg: str ):
        if sim_time > self.cancel_time:
            for cancel in self.pending_cancels:
                self.cancellations_alerts.append(cancel)
            self.pending_cancels = []
        new_time = sim_time + self.delay[init_device]
        event = ("RECEIVED CANCELLATION", init_device, self.device_id, msg, new_time)
        return event





