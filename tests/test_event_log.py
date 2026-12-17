"""SINGLETON: tek olay günlüğü, iş parçacığı güvenliği ve sisteme entegrasyon."""
import threading

from akilli_ev import Event, EventLog, LumaFactory, NovaFactory, SmartHomeFacade
from tests.helpers import QuietTestCase


def make_home():
    home = SmartHomeFacade()
    home.add_light("salon", LumaFactory())
    home.add_light("mutfak", NovaFactory())
    home.set_thermostat(LumaFactory())
    return home


class SingletonTests(QuietTestCase):
    def test_instance_returns_the_same_object(self):
        self.assertIs(EventLog.instance(), EventLog.instance())

    def test_constructor_also_returns_the_same_object(self):
        self.assertIs(EventLog(), EventLog.instance())

    def test_concurrent_first_access_creates_only_one_instance(self):
        EventLog._instance = None                 # ilk erişim yarışını yeniden kurar
        barrier = threading.Barrier(20)
        found = []

        def worker():
            barrier.wait()
            found.append(EventLog.instance())

        threads = [threading.Thread(target=worker) for _ in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(len({id(o) for o in found}), 1)
        self.assertIs(found[0], EventLog.instance())


class EventLogBehaviourTests(QuietTestCase):
    def test_record_stores_an_event_with_default_level(self):
        log = EventLog.instance()
        event = log.record("Test", "merhaba")
        self.assertEqual(log.entries(), [event])
        self.assertEqual((event.source, event.message, event.level), ("Test", "merhaba", "INFO"))

    def test_entries_can_be_filtered_by_level(self):
        log = EventLog.instance()
        log.record("A", "bilgi")
        log.record("B", "tehlike", level="ALARM")
        self.assertEqual([e.source for e in log.entries("ALARM")], ["B"])
        self.assertEqual(len(log.entries()), 2)

    def test_entries_returns_a_copy(self):
        log = EventLog.instance()
        log.record("A", "x")
        log.entries().clear()
        self.assertEqual(len(log.entries()), 1)

    def test_clear_empties_the_log(self):
        log = EventLog.instance()
        log.record("A", "x")
        log.clear()
        self.assertEqual(log.entries(), [])

    def test_concurrent_records_are_not_lost(self):
        log = EventLog.instance()

        def worker():
            for i in range(50):
                log.record("T", str(i))

        threads = [threading.Thread(target=worker) for _ in range(8)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(len(log.entries()), 400)

    def test_event_is_immutable(self):
        event = EventLog.instance().record("A", "x")
        with self.assertRaises(AttributeError):
            event.message = "değişti"

    def test_event_text_contains_level_source_and_message(self):
        text = str(Event(EventLog.instance().record("A", "x").time, "Hub", "merhaba", "ALARM"))
        self.assertIn("[ALARM] Hub: merhaba", text)


class IntegrationTests(QuietTestCase):
    def test_commands_are_recorded(self):
        home = make_home()
        home.set_light("salon", 40)
        messages = [e.message for e in home.event_history() if e.source == "Komut"]
        self.assertIn("salon ışığı %40", messages)

    def test_undo_is_recorded(self):
        home = make_home()
        home.set_light("salon", 40)
        home.undo()
        self.assertTrue(any("Geri alındı" in e.message for e in home.event_history()))

    def test_mode_change_is_recorded(self):
        home = make_home()
        home.set_mode("gece")
        self.assertIn("Mod: Gece", [e.message for e in home.event_history() if e.source == "Hub"])

    def test_alarm_is_recorded_with_alarm_level(self):
        home = make_home()
        home.set_mode("uzakta")
        home.motion("salon")
        alarms = home.event_history("ALARM")
        self.assertEqual(len(alarms), 1)
        self.assertIn("salon", alarms[0].message)

    def test_facade_history_is_the_shared_log(self):
        home = make_home()
        home.set_light("mutfak", 30)
        self.assertEqual(home.event_history(), EventLog.instance().entries())

    def test_two_facades_write_to_one_shared_log(self):
        a, b = make_home(), make_home()
        a.set_light("salon", 10)
        b.set_light("salon", 20)
        self.assertEqual(len(a.event_history()), 2)
        self.assertEqual(a.event_history(), b.event_history())
