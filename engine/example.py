"""Walk-through of the mini engine on a fictional project.   python engine/example.py"""
from trama_mini import Delegate, Directive, Fact, FactStore, Network, State, rule_height_within_zoning

facts = FactStore()
facts.set(Fact("Project A", "zoning.max_height", "16.00",
               "Zoning certificate no. 000 (example), p. 2", author="Architect C"))
facts.confirm("Project A", "zoning.max_height", by="Principal A")

state = State(facts, owners={"Project A": "Architect C"},
              proposals={"Project A": {"height": 21.2}})
net = Network([rule_height_within_zoning])

net.tick(state)
print("1. proposal at 21.2 m →", [s.title for s in net.open_signals()])

state.proposals["Project A"]["height"] = 15.8
net.tick(state)
print("2. proposal lowered to 15.8 m →", net.open_signals() or "no open signals (closed by itself)")

delegate = Delegate([Directive("variants client", "Variants are presented equally, without a recommendation.",
                               confirmed=False)], facts)
print("3.", delegate.ask("What max height do we have on Project A?", project="Project A").text)
a = delegate.ask("Can we send the client the variants with our recommendation?")
print("4.", a.text, "| desk:", delegate.desk)
delegate.keep_as_directive("variants client", "Variants are presented equally, without a recommendation.")
print("5.", delegate.ask("Can we send the client the variants with our recommendation?").text)
