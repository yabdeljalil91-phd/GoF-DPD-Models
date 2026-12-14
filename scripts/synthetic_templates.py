"""Procedural templates for synthetic GoF pattern instances (used by make_synthetic_puml.py).

Every template takes a random generator and a domain and returns (classes, rels, extra):
  classes: [(dp_role, kind, class_name, [member lines])]   (members use "S." for the system prefix, "P." for primitives)
  rels:    ["Super <|-- Sub", "Interface <|.. Impl", ...]
  extra:   additional relation lines (e.g. explicit associations)
Variation: number of concrete participants, interface vs abstract class, pattern-revealing vs neutral names,
optional members, extra noise operations. Role names follow the P-MARt vocabulary.
"""
import random

T = {"str": "S.java.lang.String", "int": "P.int", "bool": "P.boolean", "long": "P.long", "double": "P.double",
     "obj": "S.java.lang.Object", "list": "S.java.util.ArrayList", "map": "S.java.util.HashMap",
     "vec": "S.java.util.Vector", "file": "S.java.io.File", "stack": "S.java.util.Stack", "date": "S.java.util.Date"}

# Knowledge-base domains and test domains are disjoint (no test model is a renamed KB model)
KB_DOMAINS = {
    "shop": ["Order", "Cart", "Product", "Invoice", "Coupon", "Customer", "Payment", "Shipment", "Catalog", "Review"],
    "media": ["Track", "Playlist", "Album", "Stream", "Clip", "Codec", "Subtitle", "Artwork", "Podcast", "Library"],
    "docs": ["Document", "Paragraph", "Page", "Style", "Glyph", "Table", "Comment", "Revision", "Outline", "Section"],
    "net": ["Packet", "Socket", "Channel", "Datagram", "Route", "Session", "Header", "Endpoint", "Message", "Peer"],
    "hr": ["Employee", "Payroll", "Contract", "Leave", "Team", "Appraisal", "Salary", "Badge", "Shift", "Timesheet"],
    "logistics": ["Parcel", "Truck", "Warehouse", "Lane", "Pallet", "Carrier", "Manifest", "Dock", "Delivery", "Label"],
    "chat": ["Post", "Room", "Emoji", "Thread", "Mention", "Attachment", "Presence", "Reaction", "Topic", "Bot"],
    "sensor": ["Sensor", "Reading", "Gateway", "Alarm", "Device", "Threshold", "Probe", "Metric", "Firmware", "Calibration"],
    "library": ["Book", "Loan", "Member", "Shelf", "Copy", "Fine", "Reservation", "Author", "Volume", "Branch"],
    "travel": ["Flight", "Booking", "Seat", "Hotel", "Itinerary", "Passenger", "Fare", "Ticket", "Visa", "Lounge"],
}
TEST_DOMAINS = {
    "bank": ["Account", "Transfer", "Mortgage", "Card", "Statement", "Agency", "Deposit", "Rate", "Ledger", "Teller"],
    "game": ["Player", "Level", "Enemy", "Weapon", "Score", "Quest", "Sprite", "Inventory", "Spell", "Arena"],
    "ide": ["Project", "Buffer", "Symbol", "Breakpoint", "Refactoring", "Build", "Snippet", "Marker", "Workspace", "Plugin"],
    "health": ["Patient", "Appointment", "Prescription", "Ward", "Doctor", "Diagnosis", "Bed", "Vaccine", "Chart", "Referral"],
    "school": ["Student", "Course", "Grade", "Exam", "Teacher", "Classroom", "Enrollment", "Lesson", "Transcript", "Semester"],
    "weather": ["Forecast", "Station", "Radar", "Storm", "Humidity", "Wind", "Satellite", "Bulletin", "Region", "Sample"],
    "fleet": ["Vehicle", "Driver", "Trip", "FuelCard", "Garage", "Tire", "Odometer", "Dispatch", "Permit", "Toll"],
    "studio": ["Mix", "Instrument", "Take", "Effect", "Bus", "Loop", "Tempo", "Console", "Sampler", "Stem"],
}
SYSTEM_NAMES = {
    "shop": ("SynthShop v1.0", "SynthShop_v1.0", ["com", "synthshop", "store"]),
    "media": ("SynthMedia v2.1", "SynthMedia_v2.1", ["org", "synthmedia", "player"]),
    "docs": ("SynthDocs v0.9", "SynthDocs_v0.9", ["net", "synthdocs", "editor"]),
    "net": ("SynthNet v1.3", "SynthNet_v1.3", ["io", "synthnet", "transport"]),
    "hr": ("SynthHR v4.2", "SynthHR_v4.2", ["com", "synthhr", "people"]),
    "logistics": ("SynthLogistics v2.0", "SynthLogistics_v2.0", ["com", "synthlogistics", "depot"]),
    "chat": ("SynthChat v0.7", "SynthChat_v0.7", ["im", "synthchat", "server"]),
    "sensor": ("SynthSensor v1.5", "SynthSensor_v1.5", ["iot", "synthsensor", "hub"]),
    "library": ("SynthLibrary v3.1", "SynthLibrary_v3.1", ["org", "synthlibrary", "circulation"]),
    "travel": ("SynthTravel v2.4", "SynthTravel_v2.4", ["com", "synthtravel", "booking"]),
    "bank": ("SynthBank v3.0", "SynthBank_v3.0", ["com", "synthbank", "core"]),
    "game": ("SynthGame v0.5", "SynthGame_v0.5", ["org", "synthgame", "engine"]),
    "ide": ("SynthIDE v1.1", "SynthIDE_v1.1", ["dev", "synthide", "workspace"]),
    "health": ("SynthHealth v2.2", "SynthHealth_v2.2", ["org", "synthhealth", "clinic"]),
    "school": ("SynthSchool v1.8", "SynthSchool_v1.8", ["edu", "synthschool", "registry"]),
    "weather": ("SynthWeather v0.3", "SynthWeather_v0.3", ["net", "synthweather", "observ"]),
    "fleet": ("SynthFleet v5.0", "SynthFleet_v5.0", ["com", "synthfleet", "ops"]),
    "studio": ("SynthStudio v1.0", "SynthStudio_v1.0", ["audio", "synthstudio", "daw"]),
}
ADJ = ["Simple", "Default", "Fast", "Cached", "Remote", "Local", "Basic", "Advanced", "Smart", "Legacy", "Secure",
       "Batch", "Async", "Native", "Portable", "Compact", "Weighted", "Linear", "Manual", "Scheduled", "Daily", "Premium"]
VERBS = ["process", "load", "save", "sync", "update", "validate", "compute", "publish", "refresh", "export",
         "import", "check", "resolve", "apply", "prepare", "submit", "archive", "render", "schedule", "merge"]


class Ctx:
    """Random choices + unique class names for one generated model."""

    def __init__(self, rng: random.Random, nouns: list[str]):
        self.r, self.nouns, self.used = rng, nouns, set()

    def noun(self):
        return self.r.choice(self.nouns)

    def others(self, k, *exclude):
        """k distinct nouns different from the main noun(s) of the model (avoids Foo / Foo2 name clashes)."""
        return self.r.sample([x for x in self.nouns if x not in exclude], k)

    def name(self, *candidates):
        for c in candidates:
            if c not in self.used:
                self.used.add(c)
                return c
        i = 2
        while f"{candidates[0]}{i}" in self.used:
            i += 1
        self.used.add(f"{candidates[0]}{i}")
        return f"{candidates[0]}{i}"

    def pick(self, revealing, neutral, p_reveal=0.5):
        # pattern-revealing suffix with probability p_reveal, otherwise a neutral domain suffix
        return revealing if self.r.random() < p_reveal else self.r.choice(neutral)

    def adjs(self, k):
        return self.r.sample(ADJ, k)

    def verb(self):
        return self.r.choice(VERBS)

    def noise_ops(self, k_max=2):
        out = []
        for _ in range(self.r.randint(0, k_max)):
            out.append(self.r.choice([f"get{self.noun()}Count(): P.int", "toString(): S.java.lang.String",
                                      f"is{self.r.choice(['Valid', 'Enabled', 'Dirty', 'Ready'])}(): P.boolean",
                                      f"-log{self.r.choice(['Event', 'Error', 'Trace'])}(msg : S.java.lang.String)",
                                      f"getId(): P.long", f"setName(name : S.java.lang.String)"]))
        return list(dict.fromkeys(out))

    def abstract_kind(self):
        return self.r.choice(["interface", "abstract class"])


def sup(kind):
    """Generalisation arrow from a supertype of this kind."""
    return "<|.." if kind == "interface" else "<|--"


# ----------------------------------------------------------------------------------------------- creational
def abstract_factory(c: Ctx):
    fam = c.adjs(c.r.randint(2, 3))
    fn = c.noun()
    prods = c.others(c.r.randint(2, 3), fn)
    fk = c.abstract_kind()
    af = c.name(f"{fn}{c.pick('Factory', ['Kit', 'Toolkit', 'Provider'])}")
    classes, rels = [], []
    classes.append(("abstractFactory", fk, af, [f"create{p}(): {p}View" for p in prods]))
    for p in prods:
        classes.append(("abstractProduct", "interface", c.name(f"{p}View"), [f"{c.verb()}()", f"get{p}(): {T['obj']}"]))
    for a in fam:
        cf = c.name(f"{a}{af}")
        classes.append(("concreteFactory", "class", cf, [f"<<Create>> {cf}()"] + [f"create{p}(): {p}View" for p in prods]))
        rels.append(f"{af} {sup(fk)} {cf}")
        for p in prods:
            cp = c.name(f"{a}{p}View")
            classes.append(("product", "class", cp, [f"<<Create>> {cp}()", f"{c.verb()}()", f"get{p}(): {T['obj']}"] + c.noise_ops(1)))
            rels.append(f"{p}View <|.. {cp}")
    cl = c.name(f"{c.noun()}{c.r.choice(['Screen', 'Controller', 'Panel', 'Service'])}")
    classes.append(("client", "class", cl, [f"-factory: {af}", f"<<Create>> {cl}(factory : {af})", f"build(): {prods[0]}View"]))
    return classes, rels, []


def builder(c: Ctx):
    prod = c.name(f"{c.noun()}{c.r.choice(['Report', 'Package', 'Bundle', 'Summary', 'Document'])}")
    parts = c.r.sample(["Header", "Body", "Footer", "Index", "Totals", "Signature", "Attachments"], c.r.randint(2, 4))
    bk = c.abstract_kind()
    b = c.name(f"{prod}{c.pick('Builder', ['Assembler', 'Writer', 'Composer'])}")
    ops = [f"build{p}()" for p in parts] + [f"get{c.r.choice(['Result', prod])}(): {prod}"]
    classes = [("builder", bk, b, ops)]
    rels = []
    for a in c.adjs(c.r.randint(2, 3)):
        cb = c.name(f"{a}{b}")
        classes.append(("concreteBuilder", "class", cb, [f"-buffer: {T['str']}", f"<<Create>> {cb}()"] + ops))
        rels.append(f"{b} {sup(bk)} {cb}")
    classes.append(("product", "class", prod, [f"-content: {T['str']}", f"<<Create>> {prod}(content : {T['str']})", f"getContent(): {T['str']}"]))
    d = c.name(f"{prod}{c.pick('Director', ['Generator', 'Coordinator', 'Manager'])}")
    classes.append(("director", "class", d, [f"-builder: {b}", f"<<Create>> {d}(builder : {b})", f"construct(): {prod}"]))
    return classes, rels, []


def factory_method(c: Ctx):
    p = c.noun()
    pk = c.r.choice(["interface", "abstract class"])
    prod = c.name(f"{p}{c.r.choice(['Handler', 'Parser', 'Exporter', 'Connection', 'Renderer'])}")
    cr = c.name(f"{p}{c.r.choice(['Application', 'Service', 'Module', 'Workflow', 'Tool'])}")
    fm = c.r.choice(["create", "make", "new", "build"]) + prod
    classes = [("creator", "abstract class", cr, [f"#current: {prod}", f"<<Create>> {cr}()", f"#{fm}(): {prod}",
                                                   f"{c.verb()}{p}(id : {T['str']})"] + c.noise_ops(1)),
               ("product", pk, prod, [f"{c.verb()}()", f"close()"])]
    rels = []
    for a in c.adjs(c.r.randint(2, 3)):
        cc = c.name(f"{a}{cr}")
        cp = c.name(f"{a}{prod}")
        classes.append(("concreteCreator", "class", cc, [f"<<Create>> {cc}()", f"#{fm}(): {prod}"]))
        classes.append(("concreteProduct", "class", cp, [f"{c.verb()}()", "close()"] + c.noise_ops(1)))
        rels += [f"{cr} <|-- {cc}", f"{prod} {sup(pk)} {cp}"]
    return classes, rels, []


def prototype(c: Ctx):
    n = c.noun()
    pk = c.abstract_kind()
    pr = c.name(f"{n}{c.pick('Prototype', ['Shape', 'Template', 'Item', 'Element'])}")
    classes = [("prototype", pk, pr, [f"clone(): {T['obj']}", f"{c.verb()}()"] + ([f"#{n.lower()}Id: P.int"] if pk != "interface" else []))]
    rels = [f"S.java.lang.Cloneable {'<|--' if pk == 'interface' else '<|..'} {pr}"]
    for a in c.adjs(c.r.randint(2, 3)):
        cp = c.name(f"{a}{pr}")
        classes.append(("concretePrototype", "class", cp, [f"-{c.r.choice(['size', 'color', 'level', 'weight'])}: P.int",
                                                           f"<<Create>> {cp}(other : {cp})", f"clone(): {T['obj']}", f"{c.verb()}()"]))
        rels.append(f"{pr} {sup(pk)} {cp}")
    cl = c.name(f"{n}{c.r.choice(['Registry', 'Palette', 'Spawner', 'Catalog'])}")
    classes.append(("client", "class", cl, [f"-prototypes: {T['map']}", f"register(key : {T['str']}, p : {pr})",
                                            f"create(key : {T['str']}): {pr}"]))
    return classes, rels, [f'{pr} "defaultPrototype" <-- {cl}'] if c.r.random() < 0.5 else []


def singleton(c: Ctx):
    n = c.noun()
    s = c.name(f"{n}{c.r.choice(['Registry', 'Manager', 'Config', 'Cache', 'Pool', 'Directory', 'Clock', 'Tracker'])}")
    variant = c.r.randint(0, 2)
    members, rels = [], []
    if variant == 0:
        members += [f"-{{static}} instance: {s}", f"-<<Create>> {s}()", f"{{static}} getInstance(): {s}"]
    elif variant == 1:
        members += [f"{{const}} INSTANCE: {s}", f"-<<Create>> {s}()"]
    else:
        itf = c.name(f"{n}{c.r.choice(['Service', 'Provider', 'Source'])}")
        members += [f"{{const}} {c.r.choice(['ONLY', 'DEFAULT', 'SHARED'])}: {itf}", f"-<<Create>> {s}()"]
        rels.append(f"{itf} <|.. {s}")
    members += [f"-{n.lower()}s: {T['map']}", f"{c.verb()}{n}(key : {T['str']}): {T['obj']}", f"{c.verb()}()"] + c.noise_ops(2)
    return [("singleton", "class", s, members)], rels, []


# ----------------------------------------------------------------------------------------------- structural
def adapter(c: Ctx):
    n = c.noun()
    v = c.r.randint(0, 2)
    if v == 2:   # listener-style adapter (P-MARt convention): XAdapter implements XListener with empty methods
        lst = c.name(f"{n}Listener")
        evs = c.r.sample(["Added", "Removed", "Changed", "Opened", "Closed", "Moved"], c.r.randint(2, 4))
        ops = [f"{n.lower()}{e}(e : {n}Event)" for e in evs]
        ad = c.name(f"{n}Adapter")
        cl = c.name(f"{n}{c.r.choice(['Panel', 'Model', 'Monitor', 'Editor'])}")
        classes = [("client", "class", cl, [f"-listeners: {T['vec']}", f"add{n}Listener(l : {lst})", f"remove{n}Listener(l : {lst})",
                                            f"#fire{evs[0]}()"] + c.noise_ops(2)),
                   ("target", "interface", lst, ops),
                   ("adapter", "class", ad, [f"<<Create>> {ad}()"] + ops)]
        return classes, ["S.java.util.EventListener <|-- " + lst, f"{lst} <|.. {ad}"], []
    tgt = c.name(f"{n}{c.r.choice(['Store', 'Sink', 'Gateway', 'Service', 'Reader'])}")
    adt = c.name(f"{c.r.choice(['Legacy', 'External', 'Vendor', 'Old'])}{n}{c.r.choice(['Api', 'Client', 'Library', 'System'])}")
    ad = c.name(f"{adt}{c.pick('Adapter', ['Wrapper', 'Bridge', 'Connector'])}" if c.r.random() < 0.6 else f"{c.adjs(1)[0]}{tgt}")
    ops = [f"{c.verb()}{n}(id : {T['str']}): {T['obj']}", f"{c.verb()}()"]
    classes = [("target", "interface", tgt, ops),
               ("adaptee", "class", adt, [f"{c.r.choice(['fetch', 'call', 'invoke', 'query'])}Raw(code : P.int): {T['str']}",
                                          f"connect(host : {T['str']})"] + c.noise_ops(1))]
    rels = [f"{tgt} <|.. {ad}"]
    if v == 0:
        classes.append(("adapter", "class", ad, [f"-adaptee: {adt}", f"<<Create>> {ad}(a : {adt})"] + ops))
    else:
        classes.append(("adapter", "class", ad, [f"<<Create>> {ad}()"] + ops))
        rels.append(f"{adt} <|-- {ad}")
    cl = c.name(f"{n}{c.r.choice(['Controller', 'Job', 'Importer', 'Client'])}")
    classes.append(("client", "class", cl, [f"-target: {tgt}", f"run()"]))
    return classes, rels, []


def bridge(c: Ctx):
    n = c.noun()
    imp = c.name(f"{n}{c.pick('Implementor', ['Backend', 'Driver', 'Engine', 'Device'])}")
    ab = c.name(f"{n}{c.r.choice(['View', 'Channel', 'Remote', 'Shape', 'Report'])}")
    ops = [f"{c.verb()}Raw(data : P.byte)", f"{c.verb()}()"]
    classes = [("abstraction", "abstract class", ab, [f"#impl: {imp}", f"<<Create>> {ab}(impl : {imp})", f"{c.verb()}{n}()"]),
               ("implementor", "interface", imp, ops)]
    rels = []
    for a in c.adjs(2):
        ra = c.name(f"{a}{ab}")
        classes.append(("refinedAbstraction", "class", ra, [f"<<Create>> {ra}(impl : {imp})", f"{c.verb()}{n}()"] + c.noise_ops(1)))
        rels.append(f"{ab} <|-- {ra}")
    for a in c.adjs(c.r.randint(2, 3)):
        ci = c.name(f"{a}{imp}")
        classes.append(("concreteImplementor", "class", ci, ops))
        rels.append(f"{imp} <|.. {ci}")
    return classes, rels, []


def composite(c: Ctx):
    n = c.noun()
    ck = c.abstract_kind()
    comp = c.name(f"{n}{c.pick('Component', ['Node', 'Element', 'Item', 'Part'])}")
    op = f"{c.r.choice(['getTotal', 'getSize', 'render', 'count', 'evaluate'])}(): P.int"
    classes = [("component", ck, comp, [op, f"getName(): {T['str']}"])]
    rels = []
    for a in c.others(c.r.randint(2, 3), n):
        lf = c.name(f"{a}{c.r.choice(['Item', 'Leaf', 'Entry', ''])}")
        classes.append(("leaf", "class", lf, [f"-value: P.int", op, f"getName(): {T['str']}"]))
        rels.append(f"{comp} {sup(ck)} {lf}")
    co = c.name(f"{n}{c.pick('Composite', ['Group', 'Folder', 'Container', 'Bundle'])}")
    classes.append(("composite", "class", co, [f"-children: {T['list']}", f"add(c : {comp})", f"remove(c : {comp})",
                                               f"getChild(i : P.int): {comp}", op, f"getName(): {T['str']}"]))
    rels.append(f"{comp} {sup(ck)} {co}")
    return classes, rels, []


def decorator(c: Ctx):
    n = c.noun()
    comp = c.name(f"{n}{c.r.choice(['Service', 'Stream', 'Formatter', 'Source', 'Notifier'])}")
    ops = [f"{c.verb()}(input : {T['str']}): {T['str']}"]
    classes = [("component", "interface", comp, ops)]
    rels = []
    base = c.name(f"{c.adjs(1)[0]}{comp}")
    classes.append(("concreteComponent", "class", base, ops + c.noise_ops(1)))
    rels.append(f"{comp} <|.. {base}")
    dec = c.name(f"{comp}{c.pick('Decorator', ['Wrapper', 'Filter', 'Layer'])}")
    classes.append(("decorator", "abstract class", dec, [f"#inner: {comp}", f"<<Create>> {dec}(inner : {comp})"] + ops))
    rels.append(f"{comp} <|.. {dec}")
    for a in c.r.sample(["Logging", "Caching", "Encrypting", "Compressing", "Retrying", "Timing", "Auditing"], c.r.randint(2, 3)):
        cd = c.name(f"{a}{comp}")
        classes.append(("concreteDecorator", "class", cd, [f"<<Create>> {cd}(inner : {comp})"] + ops))
        rels.append(f"{dec} <|-- {cd}")
    return classes, rels, []


def facade(c: Ctx):
    n = c.noun()
    subs = [c.name(f"{x}{c.r.choice(['Service', 'Engine', 'Store', 'Validator', 'Client'])}") for x in c.others(c.r.randint(3, 5), n)]
    fa = c.name(f"{n}{c.pick('Facade', ['Gateway', 'Api', 'Coordinator', 'Desk'])}")
    classes = [("facade", "class", fa, [f"-{s[0].lower() + s[1:]}: {s}" for s in subs]
                + [f"<<Create>> {fa}()", f"{c.verb()}{n}(id : {T['str']}): P.boolean", f"{c.verb()}All()"])]
    for s in subs:
        classes.append(("subsystem", "class", s, [f"{c.verb()}(id : {T['str']})", f"{c.verb()}{c.noun()}(): P.int"] + c.noise_ops(1)))
    return classes, [], []


def flyweight(c: Ctx):
    n = c.noun()
    fw = c.name(f"{n}{c.pick('Flyweight', ['Glyph', 'Type', 'Icon', 'Style'])}")
    fac = c.name(f"{fw}{c.r.choice(['Factory', 'Pool', 'Cache'])}")
    classes = [("flyweightFactory", "class", fac, [f"-pool: {T['map']}", f"get(key : {T['str']}): {fw}", "size(): P.int"]),
               ("flyweight", "interface", fw, [f"draw(x : P.int, y : P.int, ctx : {T['obj']})"])]
    rels = []
    cf = c.name(f"Shared{fw}")
    classes.append(("concreteFlyweight", "class", cf, [f"-intrinsic: {T['str']}", f"<<Create>> {cf}(intrinsic : {T['str']})",
                                                       f"draw(x : P.int, y : P.int, ctx : {T['obj']})"]))
    rels.append(f"{fw} <|.. {cf}")
    if c.r.random() < 0.5:
        uf = c.name(f"Unshared{fw}")
        classes.append(("unsharedConcreteFlyweight", "class", uf, [f"-state: P.int", f"draw(x : P.int, y : P.int, ctx : {T['obj']})"]))
        rels.append(f"{fw} <|.. {uf}")
    cl = c.name(f"{n}{c.r.choice(['Layout', 'Scene', 'Canvas', 'Board'])}")
    classes.append(("client", "class", cl, [f"-factory: {fac}", f"-positions: P.int [*]", f"layout(text : {T['str']})"]))
    return classes, rels, []


def proxy(c: Ctx):
    n = c.noun()
    subj = c.name(f"{n}{c.r.choice(['Service', 'Repository', 'Loader', 'Image', 'Directory'])}")
    ops = [f"get{n}(id : {T['str']}): {T['obj']}", f"{c.verb()}()"]
    real = c.name(f"{c.r.choice(['Real', 'Database', 'Disk', 'Remote', 'Default'])}{subj}")
    kind = c.r.choice(["Lazy", "Caching", "Remote", "Protected", "Logging"])
    px = c.name(f"{kind}{subj}{c.pick('Proxy', ['', 'Stub', 'Handle'])}")
    extra_f = {"Lazy": [f"-loaded: P.boolean"], "Caching": [f"-cache: {T['map']}"], "Remote": [f"-host: {T['str']}", "-port: P.int"],
               "Protected": [f"-user: {T['str']}", f"-checkAccess(): P.boolean"], "Logging": [f"-log: {T['list']}"]}[kind]
    classes = [("subject", "interface", subj, ops),
               ("realSubject", "class", real, [f"<<Create>> {real}()"] + ops + c.noise_ops(1)),
               ("proxy", "class", px, [f"-real: {real if c.r.random() < 0.6 else subj}"] + extra_f + ops)]
    rels = [f"{subj} <|.. {real}", f"{subj} <|.. {px}"]
    if c.r.random() < 0.5:
        cl = c.name(f"{n}{c.r.choice(['Viewer', 'Controller', 'Client'])}")
        classes.append(("client", "class", cl, [f"-service: {subj}", "show()"]))
    return classes, rels, []


# ----------------------------------------------------------------------------------------------- behavioural
def chain_of_responsibility(c: Ctx):
    n = c.noun()
    hk = c.r.choice(["abstract class", "abstract class", "interface"])
    h = c.name(f"{n}{c.pick('Handler', ['Approver', 'Filter', 'Rule', 'Check'])}")
    req = c.name(f"{n}Request")
    hm = [f"-next: {h}", f"setNext(next : {h}): {h}", f"handle(r : {req}): P.boolean"] if hk != "interface" else \
        [f"setNext(next : {h})", f"handle(r : {req}): P.boolean"]
    classes = [("handler", hk, h, hm)]
    rels = []
    for a in c.adjs(c.r.randint(2, 4)):
        ch = c.name(f"{a}{h}")
        m = [f"handle(r : {req}): P.boolean"] + ([f"-next: {h}", f"setNext(next : {h})"] if hk == "interface" else [])
        classes.append(("concreteHandler", "class", ch, m + c.noise_ops(1)))
        rels.append(f"{h} {sup(hk)} {ch}")
    cl = c.name(f"{n}{c.r.choice(['Pipeline', 'Desk', 'Processor'])}")
    classes.append(("client", "class", cl, [f"-first: {h}", f"submit(r : {req})"]))
    return classes, rels, []


def command(c: Ctx):
    n = c.noun()
    ck = c.r.choice(["interface", "abstract class"])
    cmd = c.name(f"{n}{c.pick('Command', ['Action', 'Operation', 'Task', 'Job'])}")
    undo = c.r.random() < 0.6
    ops = ["execute()"] + (["undo()"] if undo else [])
    rcv = c.name(f"{n}{c.r.choice(['Store', 'Model', 'Buffer', 'Repository', 'Engine'])}")
    classes = [("command", ck, cmd, ops)]
    rels = []
    for v in c.r.sample(["Add", "Remove", "Rename", "Move", "Copy", "Clear", "Merge", "Split"], c.r.randint(2, 4)):
        cc = c.name(f"{v}{n}{cmd[len(n):]}")
        classes.append(("concreteCommand", "class", cc, [f"-receiver: {rcv}", f"<<Create>> {cc}(r : {rcv})"] + ops))
        rels.append(f"{cmd} {sup(ck)} {cc}")
    classes.append(("receiver", "class", rcv, [f"{c.verb()}{n}(id : {T['str']})", f"{c.verb()}()"] + c.noise_ops(1)))
    inv = c.name(f"{n}{c.r.choice(['Toolbar', 'Menu', 'Scheduler', 'History', 'Queue'])}")
    classes.append(("invoker", "class", inv, ([f"-history: {T['stack']}"] if undo else [f"-pending: {T['list']}"])
                    + [f"run(c : {cmd})"] + (["undoLast()"] if undo else [])))
    return classes, rels, []


def interpreter(c: Ctx):
    n = c.noun()
    ex = c.name(f"{n}{c.pick('Expression', ['Rule', 'Condition', 'Query', 'Term'])}")
    ctx = c.name(f"{n}{c.r.choice(['Context', 'Environment', 'Bindings'])}")
    op = f"{c.r.choice(['interpret', 'evaluate', 'matches'])}(ctx : {ctx}): P.boolean"
    classes = [("abstractExpression", "interface", ex, [op])]
    rels = []
    for t in c.r.sample(["Equals", "Contains", "GreaterThan", "Literal", "Variable", "Range"], 2):
        te = c.name(f"{t}{ex}")
        classes.append(("terminalExpression", "class", te, [f"-value: {T['str']}", op]))
        rels.append(f"{ex} <|.. {te}")
    for t in c.r.sample(["And", "Or", "Not", "Sequence"], c.r.randint(1, 2)):
        ne = c.name(f"{t}{ex}")
        fields = [f"-left: {ex}", f"-right: {ex}"] if t != "Not" else [f"-operand: {ex}"]
        classes.append(("nonterminalExpression", "class", ne, fields + [op]))
        rels.append(f"{ex} <|.. {ne}")
    classes.append(("context", "class", ctx, [f"-values: {T['map']}", f"lookup(name : {T['str']}): {T['obj']}"]))
    if c.r.random() < 0.6:
        classes.append(("client", "class", c.name(f"{n}Parser"), [f"parse(text : {T['str']}): {ex}"]))
    return classes, rels, []


def iterator(c: Ctx):
    n = c.noun()
    if c.r.random() < 0.5:   # custom iterator interface
        it = c.name(f"{n}{c.pick('Iterator', ['Cursor', 'Walker', 'Enumerator'])}")
        ag = c.name(f"{n}{c.r.choice(['Collection', 'List', 'Set', 'Archive'])}")
        ca = c.name(f"{c.adjs(1)[0]}{ag}")
        ci = c.name(f"{ca}{it[len(n):]}")
        classes = [("iterator", "interface", it, ["hasNext(): P.boolean", f"next(): {n}", "reset()"][:c.r.randint(2, 3)]),
                   ("aggregate", "interface", ag, [f"create{it[len(n):]}(): {it}", "size(): P.int"]),
                   ("concreteAggregate", "class", ca, [f"-items: {n} [*]", "-count: P.int", f"create{it[len(n):]}(): {it}", "size(): P.int"]),
                   ("concreteIterator", "class", ci, [f"-source: {ca}", "-position: P.int", "hasNext(): P.boolean", f"next(): {n}", "reset()"])]
        return classes, [f"{it} <|.. {ci}", f"{ag} <|.. {ca}"], []
    ca = c.name(f"{n}{c.r.choice(['Book', 'Registry', 'History', 'Catalog', 'Batch'])}")
    ci = c.name(f"{ca}{c.pick('Iterator', ['Cursor', 'Walker'])}")
    classes = [("concreteAggregate", "class", ca, [f"-entries: {T['obj']} [*]", "-size: P.int", f"add(e : {n})",
                                                    f"{c.r.choice(['iterator', 'elements', 'cursor'])}(): S.java.util.Iterator"]),
               ("concreteIterator", "class", ci, [f"-owner: {ca}", "-index: P.int", "hasNext(): P.boolean", f"next(): {T['obj']}", "remove()"])]
    if c.r.random() < 0.5:
        classes.append(("client", "class", c.name(f"{n}Printer"), [f"print(a : {ca})"]))
    return classes, ["S.java.util.Iterator <|.. " + ci], []


def mediator(c: Ctx):
    n = c.noun()
    mk = c.abstract_kind()
    me = c.name(f"{n}{c.pick('Mediator', ['Hub', 'Coordinator', 'Dispatcher', 'Room'])}")
    col = c.name(f"{n}{c.r.choice(['Participant', 'Widget', 'Member', 'Colleague', 'Unit'])}")
    cm = c.name(f"{c.adjs(1)[0]}{me}")
    classes = [("mediator", mk, me, [f"notify(sender : {col}, event : {T['str']})", f"register(c : {col})"]),
               ("concreteMediator", "class", cm, [f"-members: {T['list']}", f"notify(sender : {col}, event : {T['str']})", f"register(c : {col})"]),
               ("colleague", "abstract class", col, [f"#mediator: {me}", f"<<Create>> {col}(m : {me})", f"send(event : {T['str']})",
                                                    f"receive(event : {T['str']})"])]
    rels = [f"{me} {sup(mk)} {cm}"]
    for x in c.others(c.r.randint(2, 3), n):
        cc = c.name(f"{x}{col[len(n):]}")
        classes.append(("concreteColleague", "class", cc, [f"receive(event : {T['str']})"] + c.noise_ops(1)))
        rels.append(f"{col} <|-- {cc}")
    return classes, rels, []


def memento(c: Ctx):
    n = c.noun()
    mem = c.name(f"{n}{c.pick('Memento', ['Snapshot', 'State', 'Checkpoint'])}")
    org = c.name(f"{n}{c.r.choice(['Editor', 'Form', 'Session', 'Model', 'Document'])}")
    ct = c.name(f"{n}{c.r.choice(['History', 'Caretaker', 'UndoStack', 'Journal'])}")
    fields = [f"-{f}: {t}" for f, t in c.r.sample([("text", T["str"]), ("position", "P.int"), ("version", "P.long"),
                                                   ("flags", "P.int"), ("title", T["str"])], c.r.randint(2, 3))]
    classes = [("memento", "class", mem, fields + [f"<<Create>> {mem}()", f"getState(): {T['obj']}"]),
               ("originator", "class", org, fields + [f"{c.r.choice(['save', 'createMemento', 'snapshot'])}(): {mem}",
                                                      f"{c.r.choice(['restore', 'setMemento', 'rollback'])}(m : {mem})", f"{c.verb()}()"]),
               ("caretaker", "class", ct, [f"-saved: {T['stack']}", f"push(m : {mem})", f"pop(): {mem}"])]
    return classes, [], []


def observer(c: Ctx):
    n = c.noun()
    ob = c.name(f"{n}{c.pick('Observer', ['Listener', 'Watcher', 'Subscriber'])}")
    upd = f"{c.r.choice(['update', 'onChange', n.lower() + 'Changed', 'notify'])}(source : {T['obj']})"
    subj_abstract = c.r.random() < 0.4
    sb = c.name(f"{n}{c.r.choice(['Subject', 'Model', 'Feed', 'Publisher', 'Monitor'])}")
    sm = [f"-observers: {c.r.choice([T['list'], T['vec']])}", f"attach(o : {ob})", f"detach(o : {ob})", "#notifyObservers()"]
    classes = [("observer", "interface", ob, [upd]),
               ("subject", "abstract class" if subj_abstract else "class", sb, sm + ([] if subj_abstract else [f"set{n}(v : {T['obj']})"]))]
    rels = []
    if subj_abstract:
        cs = c.name(f"{c.adjs(1)[0]}{sb}")
        classes.append(("concreteSubject", "class", cs, [f"-state: {T['obj']}", f"set{n}(v : {T['obj']})"]))
        rels.append(f"{sb} <|-- {cs}")
    for x in c.r.sample(["Chart", "Log", "Badge", "Mailer", "Dashboard", "Counter", "Exporter"], c.r.randint(2, 3)):
        co = c.name(f"{n}{x}")
        classes.append(("concreteObserver", "class", co, [upd] + c.noise_ops(1)))
        rels.append(f"{ob} <|.. {co}")
    return classes, rels, []


def state(c: Ctx):
    n = c.noun()
    sk = c.abstract_kind()
    ctx = c.name(f"{n}{c.r.choice(['Session', 'Connection', 'Workflow', 'Machine', 'Order'])}")
    st = c.name(f"{n}{c.pick('State', ['Mode', 'Phase', 'Status'])}")
    evs = c.r.sample(["start", "pause", "resume", "cancel", "approve", "reject", "close", "submit"], c.r.randint(2, 3))
    classes = [("context", "class", ctx, [f"-current: {st}", f"set{st[len(n):]}(s : {st})"] + [f"{e}()" for e in evs]),
               ("state", sk, st, [f"{e}(ctx : {ctx})" for e in evs])]
    rels = []
    for x in c.r.sample(["Idle", "Running", "Paused", "Closed", "Draft", "Approved", "Rejected", "Pending", "Active"], c.r.randint(2, 4)):
        cs = c.name(f"{x}{st[len(n):]}")
        classes.append(("concreteState", "class", cs, [f"{e}(ctx : {ctx})" for e in evs]))
        rels.append(f"{st} {sup(sk)} {cs}")
    return classes, rels, []


def strategy(c: Ctx):
    n = c.noun()
    sk = c.r.choice(["interface", "interface", "abstract class"])
    st = c.name(f"{n}{c.pick('Strategy', ['Policy', 'Algorithm', 'Scheme', 'Rule'])}")
    alg = f"{c.r.choice(['compute', 'calculate', 'select', 'sort', 'score', 'route'])}(input : {T['obj']}): P.double"
    ctx = c.name(f"{n}{c.r.choice(['Calculator', 'Service', 'Planner', 'Engine', 'Ranker'])}")
    classes = [("context", "class", ctx, [f"-strategy: {st}", f"<<Create>> {ctx}(s : {st})", f"set{st[len(n):]}(s : {st})",
                                          f"{c.verb()}{n}(input : {T['obj']}): P.double"] + c.noise_ops(1)),
               ("strategy", sk, st, [alg])]
    rels = []
    for a in c.adjs(c.r.randint(2, 4)):
        cs = c.name(f"{a}{st}")
        classes.append(("concreteStrategy", "class", cs, [alg]))
        rels.append(f"{st} {sup(sk)} {cs}")
    return classes, rels, []


def template_method(c: Ctx):
    n = c.noun()
    ac = c.name(f"{c.r.choice(['Abstract', 'Base', ''])}{n}{c.r.choice(['Processor', 'Importer', 'Job', 'Exporter', 'Generator'])}")
    steps = c.r.sample(["validate", "prepare", "read", "transform", "write", "cleanup", "notify", "format"], c.r.randint(3, 4))
    tm = c.r.choice(["run", "process", "execute", "generate", f"{c.verb()}{n}"])
    classes = [("abstractClass", "abstract class", ac, [f"<<Create>> {ac}()", f"{tm}(input : {T['obj']}): P.boolean"]
                + [f"#{s}(input : {T['obj']})" for s in steps])]
    rels = []
    for a in c.adjs(c.r.randint(2, 3)):
        cc = c.name(f"{a}{ac.replace('Abstract', '').replace('Base', '')}")
        over = c.r.sample(steps, c.r.randint(1, len(steps)))
        classes.append(("concreteClass", "class", cc, [f"#{s}(input : {T['obj']})" for s in over] + c.noise_ops(1)))
        rels.append(f"{ac} <|-- {cc}")
    return classes, rels, []


def visitor(c: Ctx):
    n = c.noun()
    vk = c.r.choice(["interface", "interface", "abstract class"])
    vi = c.name(f"{n}{c.pick('Visitor', ['Walker', 'Inspector', 'Analyzer'])}")
    ek = c.abstract_kind()
    el = c.name(f"{n}{c.r.choice(['Node', 'Element', 'Item', 'Part'])}")
    elems = [c.name(f"{x}{el[len(n):]}") for x in c.others(c.r.randint(2, 4), n)]
    visits = [f"visit{e}(e : {e})" for e in elems]
    classes = [("visitor", vk, vi, visits), ("element", ek, el, [f"accept(v : {vi})"])]
    rels = []
    for a in c.r.sample(["Export", "Count", "Validate", "Print", "Price", "Index"], c.r.randint(2, 3)):
        cv = c.name(f"{a}{vi}")
        classes.append(("concreteVisitor", "class", cv, [f"-result: {T['str']}"] + visits))
        rels.append(f"{vi} {sup(vk)} {cv}")
    for e in elems:
        classes.append(("concreteElement", "class", e, [f"accept(v : {vi})", f"get{c.noun()}(): {T['obj']}"]))
        rels.append(f"{el} {sup(ek)} {e}")
    return classes, rels, []


TEMPLATES = {
    "Abstract Factory": abstract_factory, "Builder": builder, "Factory Method": factory_method, "Prototype": prototype,
    "Singleton": singleton, "Adapter": adapter, "Bridge": bridge, "Composite": composite, "Decorator": decorator,
    "Facade": facade, "Flyweight": flyweight, "Proxy": proxy, "Chain of Responsibility": chain_of_responsibility,
    "Command": command, "Interpreter": interpreter, "Iterator": iterator, "Mediator": mediator, "Memento": memento,
    "Observer": observer, "State": state, "Strategy": strategy, "Template Method": template_method, "Visitor": visitor,
}


def context_noise(c: Ctx, participants: list[str]) -> list[str]:
    """Test files only: referenced-only classes, as in the real package exports (sometimes pattern-like distractors)."""
    out = []
    for _ in range(c.r.randint(1, 4)):
        p = c.r.choice(participants)
        k = c.r.random()
        x = c.name(f"{c.noun()}{c.r.choice(['Helper', 'Util', 'Logger', 'Config', 'Dao', 'Event', 'Panel', 'Listener'])}")
        if k < 0.4:
            out.append(f'{p} "{p[0].lower() + p[1:]}" <-- {x}')
        elif k < 0.7:
            out.append(f'{x} "{x[0].lower() + x[1:]}" <-- {p}')
        else:
            out.append(f"{x} <|-- {c.name(c.adjs(1)[0] + x)}")
    if c.r.random() < 0.25:   # distractor: a referenced-only class with a static self reference (looks like a Singleton)
        x = c.name(f"{c.noun()}{c.r.choice(['Registry', 'Manager'])}")
        out.append(f'{x} "INSTANCE" <-- {x}')
    return out


def generate(pattern: str, rng: random.Random, domain: str, nouns: list[str], test: bool) -> dict:
    c = Ctx(rng, nouns)
    classes, rels, extra = TEMPLATES[pattern](c)
    spec = {"sys": domain, "classes": classes, "rels": rels, "extra": extra}
    if test:
        spec["context"] = context_noise(c, [cl[2] for cl in classes])
    return spec
