"""Generate the synthetic PlantUML models (Papyrus / P-MARt export style).

Run AFTER scripts/make_split.py (the split deletes every synthetic test model).
* PMART_PUML/knowledge_base/<Pattern>-S<nn>.puml : hand-written annotated models ('Design pattern, 'DP role)
* PMART_PUML/knowledge_base/<Pattern>-G<nn>.puml : procedurally generated annotated models (training only)
The test set contains real P-MARt models only: WRITE_SYNTHETIC_TEST = False. (If set to True, unannotated
<Pattern>-H<nn>.puml test models would be written to PMART_PUML/test/ so that every pattern has TEST_TARGET test
models; tried on 2026-12-11 and reverted: no reported result uses it, and the notebooks do not separate them.)
Templates: scripts/synthetic_templates.py (fixed seeds). KB and test models use DISJOINT domains (different
invented systems and nouns), and test models get context classes that only appear in relations (noise).
Only the 11 FOCUS patterns are written. The hand-written test specs (-T) are kept for reference, not written.
The notebooks recognise synthetic models by their system name (package "Synth...").

All systems, packages and classes are invented ("Synth*" systems); nothing is copied from the P-MARt models.
Abstract operations are not marked, as in the Papyrus exports.

Run from the repository root:  python scripts/make_synthetic_puml.py
"""
import hashlib
import random
import re
from pathlib import Path

from synthetic_templates import SYSTEM_NAMES, KB_DOMAINS, TEST_DOMAINS, generate

ROOT = Path(__file__).resolve().parents[1] / "PMART_PUML"

# name, alias, package path
SYSTEMS = {
    "shop":  ("SynthShop v1.0", "SynthShop_v1.0", ["com", "synthshop", "store"]),
    "media": ("SynthMedia v2.1", "SynthMedia_v2.1", ["org", "synthmedia", "player"]),
    "docs":  ("SynthDocs v0.9", "SynthDocs_v0.9", ["net", "synthdocs", "editor"]),
    "net":   ("SynthNet v1.3", "SynthNet_v1.3", ["io", "synthnet", "transport"]),
    "bank":  ("SynthBank v3.0", "SynthBank_v3.0", ["com", "synthbank", "core"]),
    "game":  ("SynthGame v0.5", "SynthGame_v0.5", ["org", "synthgame", "engine"]),
    "ide":   ("SynthIDE v1.1", "SynthIDE_v1.1", ["dev", "synthide", "workspace"]),
}
SYSTEMS.update(SYSTEM_NAMES)

# Number of procedurally generated models per pattern = 15 - count before generation.
# KB: count of models INDEXED by notebook 02 (P-MARt after leakage control + hand-written -S files);
# Measured on 2026-12-10 before the -G files existed.
FOCUS = ["Abstract Factory", "Adapter", "Singleton", "Template Method", "Strategy", "State", "Iterator", "Command",
         "Visitor", "Proxy", "Factory Method"]
WRITE_SYNTHETIC_TEST = False
# Test set: real P-MARt test models per pattern after the 70/30 split (counted on 2026-12-11), topped up with
# generated -H models to TEST_TARGET per pattern
TEST_TARGET = 12
COUNT_REAL_TEST = {"Abstract Factory": 4, "Adapter": 10, "Command": 3, "Factory Method": 3, "Iterator": 3, "Proxy": 1,
                   "Singleton": 8, "State": 2, "Strategy": 3, "Template Method": 5, "Visitor": 1}
N_SYNTHETIC_TEST = {p: max(0, TEST_TARGET - n) for p, n in COUNT_REAL_TEST.items()}
# Generated files removed by hand from knowledge_base/ on 2026-12-10 (before the split); not re-created.
EXCLUDED = {"Abstract Factory-G01", "Abstract Factory-G02", "Abstract Factory-G03", "Abstract Factory-G04",
            "Abstract Factory-G05", "Abstract Factory-G06", "Abstract Factory-G07"}
TARGET = 15
COUNT_BEFORE_KB = {"Abstract Factory": 5, "Builder": 7, "Factory Method": 11, "Prototype": 3, "Singleton": 14, "Adapter": 22, "Bridge": 1, "Composite": 7, "Decorator": 3, "Facade": 1, "Flyweight": 1, "Proxy": 3, "Chain of Responsibility": 1, "Command": 7, "Interpreter": 1, "Iterator": 5, "Mediator": 1, "Memento": 1, "Observer": 13, "State": 6, "Strategy": 8, "Template Method": 11, "Visitor": 2}
N_GENERATED_KB = {p: max(0, TARGET - n) for p, n in COUNT_BEFORE_KB.items()}

# In member / relation strings:  "S." -> "<system alias>."   "P." -> "JavaPrimitiveTypes."
# Each class: (role, kind, name, [members]).  rels: PlantUML generalisation / realization lines.
# context: extra lines with classes that are only referenced (test files: noise from the rest of the package).

KB = [
    dict(id="Abstract Factory-S01", sys="shop", classes=[
        ("abstractFactory", "interface", "WidgetFactory", ["createButton(label : S.java.lang.String): Button", "createPanel(): Panel"]),
        ("concreteFactory", "class", "LightWidgetFactory", ["<<Create>> LightWidgetFactory()", "createButton(label : S.java.lang.String): Button", "createPanel(): Panel"]),
        ("concreteFactory", "class", "DarkWidgetFactory", ["<<Create>> DarkWidgetFactory()", "createButton(label : S.java.lang.String): Button", "createPanel(): Panel"]),
        ("abstractProduct", "interface", "Button", ["render()", "setLabel(label : S.java.lang.String)"]),
        ("abstractProduct", "interface", "Panel", ["add(b : Button)", "render()"]),
        ("product", "class", "LightButton", ["-label: S.java.lang.String", "<<Create>> LightButton(label : S.java.lang.String)", "render()", "setLabel(label : S.java.lang.String)"]),
        ("product", "class", "DarkButton", ["-label: S.java.lang.String", "<<Create>> DarkButton(label : S.java.lang.String)", "render()", "setLabel(label : S.java.lang.String)"]),
        ("product", "class", "LightPanel", ["-buttons: S.java.util.ArrayList", "add(b : Button)", "render()"]),
        ("product", "class", "DarkPanel", ["-buttons: S.java.util.ArrayList", "add(b : Button)", "render()"]),
        ("client", "class", "StorefrontView", ["-factory: WidgetFactory", "<<Create>> StorefrontView(factory : WidgetFactory)", "buildToolbar(): Panel"]),
    ], rels=["WidgetFactory <|.. LightWidgetFactory", "WidgetFactory <|.. DarkWidgetFactory", "Button <|.. LightButton",
             "Button <|.. DarkButton", "Panel <|.. LightPanel", "Panel <|.. DarkPanel"]),

    dict(id="Abstract Factory-S02", sys="net", classes=[
        ("abstractFactory", "abstract class", "TransportFactory", ["<<Create>> TransportFactory()", "createChannel(host : S.java.lang.String, port : P.int): Channel", "createCodec(): Codec", "{static} forProtocol(name : S.java.lang.String): TransportFactory"]),
        ("concreteFactory", "class", "TcpTransportFactory", ["<<Create>> TcpTransportFactory()", "createChannel(host : S.java.lang.String, port : P.int): Channel", "createCodec(): Codec"]),
        ("concreteFactory", "class", "UdpTransportFactory", ["<<Create>> UdpTransportFactory()", "createChannel(host : S.java.lang.String, port : P.int): Channel", "createCodec(): Codec"]),
        ("abstractProduct", "interface", "Channel", ["open()", "close()", "send(data : P.byte)"]),
        ("abstractProduct", "interface", "Codec", ["encode(msg : S.java.lang.Object): P.byte", "decode(data : P.byte): S.java.lang.Object"]),
        ("product", "class", "TcpChannel", ["-socket: S.java.net.Socket", "<<Create>> TcpChannel(host : S.java.lang.String, port : P.int)", "open()", "close()", "send(data : P.byte)"]),
        ("product", "class", "UdpChannel", ["-datagram: S.java.net.DatagramSocket", "<<Create>> UdpChannel(host : S.java.lang.String, port : P.int)", "open()", "close()", "send(data : P.byte)"]),
        ("product", "class", "FramedCodec", ["encode(msg : S.java.lang.Object): P.byte", "decode(data : P.byte): S.java.lang.Object"]),
        ("client", "class", "Session", ["-channel: Channel", "-codec: Codec", "<<Create>> Session(factory : TransportFactory)", "write(msg : S.java.lang.Object)"]),
    ], rels=["TransportFactory <|-- TcpTransportFactory", "TransportFactory <|-- UdpTransportFactory", "Channel <|.. TcpChannel",
             "Channel <|.. UdpChannel", "Codec <|.. FramedCodec"]),

    dict(id="Abstract Factory-S03", sys="docs", classes=[
        ("abstractFactory", "interface", "ExportKit", ["createWriter(out : S.java.io.OutputStream): DocWriter", "createStyler(): Styler"]),
        ("concreteFactory", "class", "HtmlExportKit", ["createWriter(out : S.java.io.OutputStream): DocWriter", "createStyler(): Styler"]),
        ("concreteFactory", "class", "PdfExportKit", ["-pageSize: S.java.lang.String", "createWriter(out : S.java.io.OutputStream): DocWriter", "createStyler(): Styler"]),
        ("abstractProduct", "abstract class", "DocWriter", ["#out: S.java.io.OutputStream", "<<Create>> DocWriter(out : S.java.io.OutputStream)", "writeHeading(text : S.java.lang.String)", "writeParagraph(text : S.java.lang.String)"]),
        ("abstractProduct", "interface", "Styler", ["style(text : S.java.lang.String): S.java.lang.String"]),
        ("product", "class", "HtmlWriter", ["<<Create>> HtmlWriter(out : S.java.io.OutputStream)", "writeHeading(text : S.java.lang.String)", "writeParagraph(text : S.java.lang.String)"]),
        ("product", "class", "PdfWriter", ["<<Create>> PdfWriter(out : S.java.io.OutputStream)", "writeHeading(text : S.java.lang.String)", "writeParagraph(text : S.java.lang.String)"]),
        ("product", "class", "CssStyler", ["style(text : S.java.lang.String): S.java.lang.String"]),
        ("client", "class", "ExportCommandHandler", ["-kit: ExportKit", "handleExport(doc : Document, out : S.java.io.OutputStream)"]),
    ], rels=["ExportKit <|.. HtmlExportKit", "ExportKit <|.. PdfExportKit", "DocWriter <|-- HtmlWriter", "DocWriter <|-- PdfWriter",
             "Styler <|.. CssStyler"]),

    dict(id="Builder-S01", sys="docs", classes=[
        ("builder", "abstract class", "ReportBuilder", ["<<Create>> ReportBuilder()", "buildTitle(title : S.java.lang.String)", "buildSection(heading : S.java.lang.String, body : S.java.lang.String)", "buildFooter()", "getReport(): Report"]),
        ("concreteBuilder", "class", "HtmlReportBuilder", ["-html: S.java.lang.StringBuffer", "<<Create>> HtmlReportBuilder()", "buildTitle(title : S.java.lang.String)", "buildSection(heading : S.java.lang.String, body : S.java.lang.String)", "buildFooter()", "getReport(): Report"]),
        ("concreteBuilder", "class", "PlainTextReportBuilder", ["-text: S.java.lang.StringBuffer", "buildTitle(title : S.java.lang.String)", "buildSection(heading : S.java.lang.String, body : S.java.lang.String)", "buildFooter()", "getReport(): Report"]),
        ("product", "class", "Report", ["-content: S.java.lang.String", "-mimeType: S.java.lang.String", "<<Create>> Report(content : S.java.lang.String, mimeType : S.java.lang.String)", "getContent(): S.java.lang.String"]),
        ("director", "class", "ReportDirector", ["-builder: ReportBuilder", "<<Create>> ReportDirector(builder : ReportBuilder)", "construct(data : ReportData): Report"]),
    ], rels=["ReportBuilder <|-- HtmlReportBuilder", "ReportBuilder <|-- PlainTextReportBuilder"]),

    dict(id="Factory Method-S01", sys="media", classes=[
        ("creator", "abstract class", "PlayerSession", ["#decoder: Decoder", "<<Create>> PlayerSession()", "#createDecoder(): Decoder", "play(source : S.java.io.InputStream)", "stop()"]),
        ("concreteCreator", "class", "Mp3PlayerSession", ["<<Create>> Mp3PlayerSession()", "#createDecoder(): Decoder"]),
        ("concreteCreator", "class", "FlacPlayerSession", ["<<Create>> FlacPlayerSession()", "#createDecoder(): Decoder"]),
        ("product", "interface", "Decoder", ["decode(frame : P.byte): P.short", "getSampleRate(): P.int"]),
        ("concreteProduct", "class", "Mp3Decoder", ["-bitRate: P.int", "decode(frame : P.byte): P.short", "getSampleRate(): P.int"]),
        ("concreteProduct", "class", "FlacDecoder", ["-blockSize: P.int", "decode(frame : P.byte): P.short", "getSampleRate(): P.int"]),
    ], rels=["PlayerSession <|-- Mp3PlayerSession", "PlayerSession <|-- FlacPlayerSession", "Decoder <|.. Mp3Decoder", "Decoder <|.. FlacDecoder"]),

    dict(id="Prototype-S01", sys="docs", classes=[
        ("prototype", "abstract class", "Graphic", ["#x: P.int", "#y: P.int", "<<Create>> Graphic()", "clone(): S.java.lang.Object", "moveTo(x : P.int, y : P.int)", "draw(g : S.java.awt.Graphics)"]),
        ("concretePrototype", "class", "CircleGraphic", ["-radius: P.int", "clone(): S.java.lang.Object", "draw(g : S.java.awt.Graphics)"]),
        ("concretePrototype", "class", "TextGraphic", ["-text: S.java.lang.String", "-font: S.java.awt.Font", "clone(): S.java.lang.Object", "draw(g : S.java.awt.Graphics)"]),
        ("client", "class", "GraphicPalette", ["-prototypes: S.java.util.HashMap", "register(key : S.java.lang.String, prototype : Graphic)", "newGraphic(key : S.java.lang.String): Graphic"]),
    ], rels=["S.java.lang.Cloneable <|.. Graphic", "Graphic <|-- CircleGraphic", "Graphic <|-- TextGraphic"],
        extra=['Graphic "selection" <-- GraphicPalette']),

    dict(id="Singleton-S01", sys="net", classes=[
        ("singleton", "class", "ConnectionPool", ["-{static} instance: ConnectionPool", "-available: S.java.util.LinkedList", "-maxSize: P.int", "-<<Create>> ConnectionPool()", "{static} getInstance(): ConnectionPool", "acquire(): PooledConnection", "release(c : PooledConnection)", "size(): P.int"]),
    ], rels=[]),

    dict(id="Singleton-S02", sys="shop", classes=[
        ("singleton", "class", "DefaultSettings", ["{const} INSTANCE: Settings", "-values: S.java.util.Properties", "-<<Create>> DefaultSettings()", "getProperty(key : S.java.lang.String): S.java.lang.String", "reload()"]),
    ], rels=["Settings <|.. DefaultSettings"]),

    dict(id="Adapter-S01", sys="media", classes=[
        ("target", "interface", "AudioSink", ["open(format : AudioFormat)", "write(samples : P.short, count : P.int)", "close()"]),
        ("adaptee", "class", "LegacyWaveDevice", ["-handle: P.long", "<<Create>> LegacyWaveDevice(deviceId : P.int)", "waveOutOpen(rate : P.int, bits : P.int)", "waveOutWrite(buffer : P.byte)", "waveOutClose()"]),
        ("adapter", "class", "WaveDeviceSinkAdapter", ["-device: LegacyWaveDevice", "<<Create>> WaveDeviceSinkAdapter(device : LegacyWaveDevice)", "open(format : AudioFormat)", "write(samples : P.short, count : P.int)", "close()"]),
        ("client", "class", "Mixer", ["-sink: AudioSink", "<<Create>> Mixer(sink : AudioSink)", "mix(tracks : Track)"]),
    ], rels=["AudioSink <|.. WaveDeviceSinkAdapter"]),

    dict(id="Adapter-S02", sys="docs", classes=[
        ("client", "class", "EditorPane", ["-documentListeners: S.java.util.Vector", "-text: S.java.lang.StringBuffer", "<<Create>> EditorPane()", "addDocumentEventListener(l : DocumentEventListener)", "removeDocumentEventListener(l : DocumentEventListener)", "insert(offset : P.int, s : S.java.lang.String)", "remove(offset : P.int, length : P.int)", "#fireTextInserted(offset : P.int, length : P.int)"]),
        ("target", "interface", "DocumentEventListener", ["textInserted(offset : P.int, length : P.int)", "textRemoved(offset : P.int, length : P.int)", "styleChanged()"]),
        ("adapter", "class", "DocumentEventAdapter", ["<<Create>> DocumentEventAdapter()", "textInserted(offset : P.int, length : P.int)", "textRemoved(offset : P.int, length : P.int)", "styleChanged()"]),
    ], rels=["S.java.util.EventListener <|-- DocumentEventListener", "DocumentEventListener <|.. DocumentEventAdapter", "S.javax.swing.JComponent <|-- EditorPane"]),

    dict(id="Adapter-S03", sys="net", classes=[
        ("client", "class", "MessageBus", ["-listeners: S.java.util.ArrayList", "addMessageListener(l : MessageListener)", "publish(m : Message)"]),
        ("target", "interface", "MessageListener", ["messageReceived(m : Message)", "connectionLost(reason : S.java.lang.String)"]),
        ("adapter", "class", "AuditMessageAdapter", ["-auditLog: AuditLog", "<<Create>> AuditMessageAdapter(log : AuditLog)", "messageReceived(m : Message)", "connectionLost(reason : S.java.lang.String)"]),
        ("adaptee", "class", "AuditLog", ["-file: S.java.io.File", "<<Create>> AuditLog(file : S.java.io.File)", "appendEntry(category : S.java.lang.String, text : S.java.lang.String)"]),
    ], rels=["S.java.util.EventListener <|-- MessageListener", "MessageListener <|.. AuditMessageAdapter"]),

    dict(id="Bridge-S01", sys="media", classes=[
        ("abstraction", "abstract class", "VideoView", ["#renderer: FrameRenderer", "<<Create>> VideoView(renderer : FrameRenderer)", "showFrame(frame : Frame)", "resize(w : P.int, h : P.int)"]),
        ("refinedAbstraction", "class", "FullScreenView", ["<<Create>> FullScreenView(renderer : FrameRenderer)", "showFrame(frame : Frame)"]),
        ("refinedAbstraction", "class", "WindowedView", ["-title: S.java.lang.String", "<<Create>> WindowedView(renderer : FrameRenderer)", "showFrame(frame : Frame)"]),
        ("implementor", "interface", "FrameRenderer", ["drawPixels(data : P.int, w : P.int, h : P.int)", "clear()"]),
        ("concreteImplementor", "class", "OpenGlFrameRenderer", ["drawPixels(data : P.int, w : P.int, h : P.int)", "clear()"]),
        ("concreteImplementor", "class", "SoftwareFrameRenderer", ["-buffer: S.java.awt.image.BufferedImage", "drawPixels(data : P.int, w : P.int, h : P.int)", "clear()"]),
    ], rels=["VideoView <|-- FullScreenView", "VideoView <|-- WindowedView", "FrameRenderer <|.. OpenGlFrameRenderer", "FrameRenderer <|.. SoftwareFrameRenderer"]),

    dict(id="Composite-S01", sys="docs", classes=[
        ("component", "abstract class", "DocElement", ["#parent: Section", "<<Create>> DocElement()", "render(out : S.java.io.Writer)", "getWordCount(): P.int"]),
        ("leaf", "class", "Paragraph", ["-text: S.java.lang.String", "render(out : S.java.io.Writer)", "getWordCount(): P.int"]),
        ("leaf", "class", "Figure", ["-caption: S.java.lang.String", "render(out : S.java.io.Writer)", "getWordCount(): P.int"]),
        ("composite", "class", "Section", ["-children: S.java.util.ArrayList", "-title: S.java.lang.String", "add(e : DocElement)", "remove(e : DocElement)", "getChild(i : P.int): DocElement", "render(out : S.java.io.Writer)", "getWordCount(): P.int"]),
    ], rels=["DocElement <|-- Paragraph", "DocElement <|-- Figure", "DocElement <|-- Section"]),

    dict(id="Decorator-S01", sys="net", classes=[
        ("component", "interface", "ByteStream", ["read(buf : P.byte): P.int", "write(buf : P.byte)", "close()"]),
        ("concreteComponent", "class", "SocketByteStream", ["-socket: S.java.net.Socket", "read(buf : P.byte): P.int", "write(buf : P.byte)", "close()"]),
        ("decorator", "abstract class", "ByteStreamDecorator", ["#inner: ByteStream", "<<Create>> ByteStreamDecorator(inner : ByteStream)", "read(buf : P.byte): P.int", "write(buf : P.byte)", "close()"]),
        ("concreteDecorator", "class", "CompressingStream", ["-level: P.int", "<<Create>> CompressingStream(inner : ByteStream)", "read(buf : P.byte): P.int", "write(buf : P.byte)"]),
        ("concreteDecorator", "class", "EncryptingStream", ["-key: P.byte", "<<Create>> EncryptingStream(inner : ByteStream, key : P.byte)", "read(buf : P.byte): P.int", "write(buf : P.byte)"]),
    ], rels=["ByteStream <|.. SocketByteStream", "ByteStream <|.. ByteStreamDecorator", "ByteStreamDecorator <|-- CompressingStream", "ByteStreamDecorator <|-- EncryptingStream"]),

    dict(id="Facade-S01", sys="shop", classes=[
        ("facade", "class", "CheckoutFacade", ["-inventory: InventoryService", "-payments: PaymentGateway", "-shipping: ShippingService", "-invoices: InvoiceGenerator", "<<Create>> CheckoutFacade()", "placeOrder(cart : Cart, card : S.java.lang.String): S.java.lang.String"]),
        ("subsystem", "class", "InventoryService", ["reserve(sku : S.java.lang.String, qty : P.int): P.boolean", "release(sku : S.java.lang.String, qty : P.int)"]),
        ("subsystem", "class", "PaymentGateway", ["-merchantId: S.java.lang.String", "charge(card : S.java.lang.String, amount : P.double): S.java.lang.String"]),
        ("subsystem", "class", "ShippingService", ["schedulePickup(orderId : S.java.lang.String)", "estimateDays(zip : S.java.lang.String): P.int"]),
        ("subsystem", "class", "InvoiceGenerator", ["generate(orderId : S.java.lang.String, amount : P.double): S.java.io.File"]),
    ], rels=[]),

    dict(id="Flyweight-S01", sys="docs", classes=[
        ("flyweightFactory", "class", "GlyphFactory", ["-pool: S.java.util.HashMap", "getGlyph(c : P.char, font : S.java.awt.Font): Glyph", "poolSize(): P.int"]),
        ("flyweight", "interface", "Glyph", ["draw(g : S.java.awt.Graphics, x : P.int, y : P.int)", "getAdvance(): P.int"]),
        ("concreteFlyweight", "class", "CharacterGlyph", ["-symbol: P.char", "-font: S.java.awt.Font", "<<Create>> CharacterGlyph(symbol : P.char, font : S.java.awt.Font)", "draw(g : S.java.awt.Graphics, x : P.int, y : P.int)", "getAdvance(): P.int"]),
        ("client", "class", "TextLayout", ["-factory: GlyphFactory", "-positions: P.int [*]", "layout(text : S.java.lang.String)"]),
    ], rels=["Glyph <|.. CharacterGlyph"]),

    dict(id="Proxy-S01", sys="media", classes=[
        ("subject", "interface", "Artwork", ["display(g : S.java.awt.Graphics)", "getWidth(): P.int", "getHeight(): P.int"]),
        ("realSubject", "class", "HighResArtwork", ["-pixels: S.java.awt.image.BufferedImage", "<<Create>> HighResArtwork(path : S.java.lang.String)", "display(g : S.java.awt.Graphics)", "getWidth(): P.int", "getHeight(): P.int"]),
        ("proxy", "class", "LazyArtworkProxy", ["-path: S.java.lang.String", "-real: HighResArtwork", "<<Create>> LazyArtworkProxy(path : S.java.lang.String)", "display(g : S.java.awt.Graphics)", "getWidth(): P.int", "getHeight(): P.int", "-load()"]),
        ("client", "class", "AlbumGrid", ["-covers: S.java.util.ArrayList", "paint(g : S.java.awt.Graphics)"]),
    ], rels=["Artwork <|.. HighResArtwork", "Artwork <|.. LazyArtworkProxy"]),

    dict(id="Proxy-S02", sys="net", classes=[
        ("subject", "interface", "RemoteDirectory", ["lookup(name : S.java.lang.String): S.java.lang.Object", "bind(name : S.java.lang.String, value : S.java.lang.Object)"]),
        ("realSubject", "class", "DirectoryServer", ["-entries: S.java.util.Hashtable", "lookup(name : S.java.lang.String): S.java.lang.Object", "bind(name : S.java.lang.String, value : S.java.lang.Object)"]),
        ("proxy", "class", "DirectoryStub", ["-host: S.java.lang.String", "-port: P.int", "-delegate: RemoteDirectory", "<<Create>> DirectoryStub(host : S.java.lang.String, port : P.int)", "lookup(name : S.java.lang.String): S.java.lang.Object", "bind(name : S.java.lang.String, value : S.java.lang.Object)", "-connect()"]),
    ], rels=["RemoteDirectory <|.. DirectoryServer", "RemoteDirectory <|.. DirectoryStub"]),

    dict(id="Chain of Responsibility-S01", sys="shop", classes=[
        ("handler", "abstract class", "DiscountRule", ["-next: DiscountRule", "<<Create>> DiscountRule()", "setNext(next : DiscountRule): DiscountRule", "apply(order : Order): P.double", "#passToNext(order : Order): P.double"]),
        ("concreteHandler", "class", "SeasonalDiscountRule", ["-season: S.java.lang.String", "apply(order : Order): P.double"]),
        ("concreteHandler", "class", "LoyaltyDiscountRule", ["-minPoints: P.int", "apply(order : Order): P.double"]),
        ("concreteHandler", "class", "CouponDiscountRule", ["-code: S.java.lang.String", "apply(order : Order): P.double"]),
        ("client", "class", "PricingEngine", ["-firstRule: DiscountRule", "price(order : Order): P.double"]),
    ], rels=["DiscountRule <|-- SeasonalDiscountRule", "DiscountRule <|-- LoyaltyDiscountRule", "DiscountRule <|-- CouponDiscountRule"]),

    dict(id="Command-S01", sys="docs", classes=[
        ("command", "interface", "EditCommand", ["execute()", "undo()"]),
        ("concreteCommand", "class", "InsertTextCommand", ["-buffer: TextBuffer", "-offset: P.int", "-text: S.java.lang.String", "<<Create>> InsertTextCommand(buffer : TextBuffer, offset : P.int, text : S.java.lang.String)", "execute()", "undo()"]),
        ("concreteCommand", "class", "DeleteTextCommand", ["-buffer: TextBuffer", "-offset: P.int", "-removed: S.java.lang.String", "execute()", "undo()"]),
        ("receiver", "class", "TextBuffer", ["-content: S.java.lang.StringBuffer", "insert(offset : P.int, s : S.java.lang.String)", "delete(offset : P.int, length : P.int): S.java.lang.String"]),
        ("invoker", "class", "UndoManager", ["-done: S.java.util.Stack", "-undone: S.java.util.Stack", "perform(c : EditCommand)", "undoLast()", "redoLast()"]),
        ("client", "class", "EditorController", ["-undoManager: UndoManager", "-buffer: TextBuffer", "onKeyTyped(c : P.char)"]),
    ], rels=["EditCommand <|.. InsertTextCommand", "EditCommand <|.. DeleteTextCommand"]),

    dict(id="Interpreter-S01", sys="net", classes=[
        ("abstractExpression", "interface", "FilterExpression", ["matches(p : Packet): P.boolean"]),
        ("nonterminalExpression", "class", "AndFilter", ["-left: FilterExpression", "-right: FilterExpression", "<<Create>> AndFilter(left : FilterExpression, right : FilterExpression)", "matches(p : Packet): P.boolean"]),
        ("nonterminalExpression", "class", "NotFilter", ["-operand: FilterExpression", "<<Create>> NotFilter(operand : FilterExpression)", "matches(p : Packet): P.boolean"]),
        ("terminalExpression", "class", "PortFilter", ["-port: P.int", "matches(p : Packet): P.boolean"]),
        ("terminalExpression", "class", "ProtocolFilter", ["-protocol: S.java.lang.String", "matches(p : Packet): P.boolean"]),
        ("context", "class", "Packet", ["-port: P.int", "-protocol: S.java.lang.String", "getPort(): P.int", "getProtocol(): S.java.lang.String"]),
        ("client", "class", "FilterParser", ["parse(expr : S.java.lang.String): FilterExpression"]),
    ], rels=["FilterExpression <|.. AndFilter", "FilterExpression <|.. NotFilter", "FilterExpression <|.. PortFilter", "FilterExpression <|.. ProtocolFilter"]),

    dict(id="Iterator-S01", sys="media", classes=[
        ("aggregate", "interface", "TrackCollection", ["createIterator(): TrackIterator", "count(): P.int"]),
        ("concreteAggregate", "class", "ShufflePlaylist", ["-tracks: S.java.util.ArrayList", "-seed: P.long", "createIterator(): TrackIterator", "count(): P.int", "add(t : Track)"]),
        ("iterator", "interface", "TrackIterator", ["hasNext(): P.boolean", "next(): Track", "reset()"]),
        ("concreteIterator", "class", "ShuffleIterator", ["-order: P.int [*]", "-position: P.int", "-playlist: ShufflePlaylist", "hasNext(): P.boolean", "next(): Track", "reset()"]),
    ], rels=["TrackCollection <|.. ShufflePlaylist", "TrackIterator <|.. ShuffleIterator"]),

    dict(id="Iterator-S02", sys="shop", classes=[
        ("concreteAggregate", "class", "ProductCatalog", ["-products: S.java.lang.Object [*]", "-count: P.int", "iterator(): S.java.util.Iterator", "add(p : Product)"]),
        ("concreteIterator", "class", "CatalogIterator", ["-catalog: ProductCatalog", "-cursor: P.int", "<<Create>> CatalogIterator(catalog : ProductCatalog)", "hasNext(): P.boolean", "next(): S.java.lang.Object", "remove()"]),
        ("client", "class", "CatalogPrinter", ["print(c : ProductCatalog, out : S.java.io.PrintStream)"]),
    ], rels=["S.java.util.Iterator <|.. CatalogIterator"]),

    dict(id="Mediator-S01", sys="shop", classes=[
        ("mediator", "interface", "SupportDesk", ["route(from : Participant, text : S.java.lang.String)", "join(p : Participant)"]),
        ("concreteMediator", "class", "LiveSupportDesk", ["-participants: S.java.util.ArrayList", "route(from : Participant, text : S.java.lang.String)", "join(p : Participant)"]),
        ("colleague", "abstract class", "Participant", ["#desk: SupportDesk", "#name: S.java.lang.String", "<<Create>> Participant(desk : SupportDesk, name : S.java.lang.String)", "send(text : S.java.lang.String)", "receive(text : S.java.lang.String)"]),
        ("concreteColleague", "class", "Customer", ["receive(text : S.java.lang.String)"]),
        ("concreteColleague", "class", "SupportAgent", ["-queue: S.java.util.LinkedList", "receive(text : S.java.lang.String)"]),
    ], rels=["SupportDesk <|.. LiveSupportDesk", "Participant <|-- Customer", "Participant <|-- SupportAgent"]),

    dict(id="Memento-S01", sys="docs", classes=[
        ("memento", "class", "EditorSnapshot", ["-text: S.java.lang.String", "-caret: P.int", "<<Create>> EditorSnapshot(text : S.java.lang.String, caret : P.int)", "getText(): S.java.lang.String", "getCaret(): P.int"]),
        ("originator", "class", "DocumentEditor", ["-text: S.java.lang.String", "-caret: P.int", "snapshot(): EditorSnapshot", "restore(s : EditorSnapshot)", "type(s : S.java.lang.String)"]),
        ("caretaker", "class", "EditHistory", ["-snapshots: S.java.util.Stack", "push(s : EditorSnapshot)", "pop(): EditorSnapshot"]),
    ], rels=[]),

    dict(id="Observer-S01", sys="media", classes=[
        ("observer", "interface", "PlaybackListener", ["positionChanged(ms : P.long)", "trackChanged(t : Track)"]),
        ("concreteSubject", "class", "MediaEngine", ["-listeners: S.java.util.ArrayList", "-position: P.long", "addPlaybackListener(l : PlaybackListener)", "removePlaybackListener(l : PlaybackListener)", "#firePositionChanged()", "seek(ms : P.long)"]),
        ("concreteObserver", "class", "ProgressSlider", ["-engine: MediaEngine", "positionChanged(ms : P.long)", "trackChanged(t : Track)"]),
        ("concreteObserver", "class", "NowPlayingLabel", ["positionChanged(ms : P.long)", "trackChanged(t : Track)"]),
    ], rels=["S.java.util.EventListener <|-- PlaybackListener", "PlaybackListener <|.. ProgressSlider", "PlaybackListener <|.. NowPlayingLabel"]),

    dict(id="State-S01", sys="net", classes=[
        ("context", "class", "Connection", ["-state: ConnectionState", "<<Create>> Connection()", "open()", "close()", "send(data : P.byte)", "setState(s : ConnectionState)"]),
        ("state", "interface", "ConnectionState", ["open(c : Connection)", "close(c : Connection)", "send(c : Connection, data : P.byte)"]),
        ("concreteState", "class", "ClosedState", ["open(c : Connection)", "close(c : Connection)", "send(c : Connection, data : P.byte)"]),
        ("concreteState", "class", "EstablishedState", ["open(c : Connection)", "close(c : Connection)", "send(c : Connection, data : P.byte)"]),
        ("concreteState", "class", "ListeningState", ["open(c : Connection)", "close(c : Connection)", "send(c : Connection, data : P.byte)"]),
    ], rels=["ConnectionState <|.. ClosedState", "ConnectionState <|.. EstablishedState", "ConnectionState <|.. ListeningState"]),

    dict(id="Strategy-S01", sys="shop", classes=[
        ("context", "class", "ShippingCalculator", ["-strategy: ShippingCostStrategy", "<<Create>> ShippingCalculator(s : ShippingCostStrategy)", "setStrategy(s : ShippingCostStrategy)", "cost(order : Order): P.double"]),
        ("strategy", "interface", "ShippingCostStrategy", ["calculate(order : Order): P.double"]),
        ("concreteStrategy", "class", "FlatRateShipping", ["-rate: P.double", "calculate(order : Order): P.double"]),
        ("concreteStrategy", "class", "WeightBasedShipping", ["-perKilo: P.double", "calculate(order : Order): P.double"]),
    ], rels=["ShippingCostStrategy <|.. FlatRateShipping", "ShippingCostStrategy <|.. WeightBasedShipping"]),

    dict(id="Template Method-S01", sys="media", classes=[
        ("abstractClass", "abstract class", "MediaImporter", ["<<Create>> MediaImporter()", "importFile(f : S.java.io.File): Track", "#readHeader(in : S.java.io.InputStream): S.java.util.Map", "#decodeFrames(in : S.java.io.InputStream): P.int", "#createLibraryEntry(meta : S.java.util.Map): Track", "#validate(f : S.java.io.File): P.boolean"]),
        ("concreteClass", "class", "Mp4Importer", ["#readHeader(in : S.java.io.InputStream): S.java.util.Map", "#decodeFrames(in : S.java.io.InputStream): P.int"]),
        ("concreteClass", "class", "MatroskaImporter", ["#readHeader(in : S.java.io.InputStream): S.java.util.Map", "#decodeFrames(in : S.java.io.InputStream): P.int", "#validate(f : S.java.io.File): P.boolean"]),
    ], rels=["MediaImporter <|-- Mp4Importer", "MediaImporter <|-- MatroskaImporter"]),

    dict(id="Visitor-S01", sys="docs", classes=[
        ("visitor", "interface", "DocNodeVisitor", ["visitParagraph(p : ParagraphNode)", "visitTable(t : TableNode)", "visitImage(i : ImageNode)"]),
        ("concreteVisitor", "class", "WordCountVisitor", ["-count: P.int", "visitParagraph(p : ParagraphNode)", "visitTable(t : TableNode)", "visitImage(i : ImageNode)", "getCount(): P.int"]),
        ("concreteVisitor", "class", "HtmlExportVisitor", ["-out: S.java.lang.StringBuffer", "visitParagraph(p : ParagraphNode)", "visitTable(t : TableNode)", "visitImage(i : ImageNode)"]),
        ("element", "interface", "DocNode", ["accept(v : DocNodeVisitor)"]),
        ("concreteElement", "class", "ParagraphNode", ["-text: S.java.lang.String", "accept(v : DocNodeVisitor)"]),
        ("concreteElement", "class", "TableNode", ["-rows: P.int", "-cols: P.int", "accept(v : DocNodeVisitor)"]),
        ("concreteElement", "class", "ImageNode", ["-src: S.java.lang.String", "accept(v : DocNodeVisitor)"]),
    ], rels=["DocNodeVisitor <|.. WordCountVisitor", "DocNodeVisitor <|.. HtmlExportVisitor", "DocNode <|.. ParagraphNode", "DocNode <|.. TableNode", "DocNode <|.. ImageNode"]),

    dict(id="Visitor-S02", sys="net", classes=[
        ("visitor", "abstract class", "FrameVisitor", ["visitDataFrame(f : DataFrame)", "visitControlFrame(f : ControlFrame)"]),
        ("concreteVisitor", "class", "FrameStatistics", ["-dataBytes: P.long", "-controlFrames: P.int", "visitDataFrame(f : DataFrame)", "visitControlFrame(f : ControlFrame)"]),
        ("element", "abstract class", "Frame", ["#length: P.int", "accept(v : FrameVisitor)"]),
        ("concreteElement", "class", "DataFrame", ["-payload: P.byte [*]", "accept(v : FrameVisitor)"]),
        ("concreteElement", "class", "ControlFrame", ["-opcode: P.int", "accept(v : FrameVisitor)"]),
    ], rels=["FrameVisitor <|-- FrameStatistics", "Frame <|-- DataFrame", "Frame <|-- ControlFrame"]),
]

TEST = [
    dict(id="Abstract Factory-T01", sys="game", classes=[
        ("", "interface", "EnemyFactory", ["createSoldier(level : P.int): Soldier", "createVehicle(): Vehicle"]),
        ("", "class", "DesertEnemyFactory", ["createSoldier(level : P.int): Soldier", "createVehicle(): Vehicle"]),
        ("", "class", "ArcticEnemyFactory", ["createSoldier(level : P.int): Soldier", "createVehicle(): Vehicle"]),
        ("", "interface", "Soldier", ["attack(target : Unit)", "getHealth(): P.int"]),
        ("", "interface", "Vehicle", ["move(dx : P.int, dy : P.int)"]),
        ("", "class", "DesertSoldier", ["-health: P.int", "attack(target : Unit)", "getHealth(): P.int"]),
        ("", "class", "ArcticSoldier", ["-health: P.int", "-frozen: P.boolean", "attack(target : Unit)", "getHealth(): P.int"]),
        ("", "class", "DesertBuggy", ["move(dx : P.int, dy : P.int)"]),
        ("", "class", "Snowmobile", ["move(dx : P.int, dy : P.int)"]),
    ], rels=["EnemyFactory <|.. DesertEnemyFactory", "EnemyFactory <|.. ArcticEnemyFactory", "Soldier <|.. DesertSoldier", "Soldier <|.. ArcticSoldier",
             "Vehicle <|.. DesertBuggy", "Vehicle <|.. Snowmobile"],
        context=['EnemyFactory "spawner" <-- LevelLoader', 'S.java.util.ArrayList "units" <-- LevelLoader', 'Unit <|-- Soldier2D', 'GameClock "clock" <-- LevelLoader']),

    dict(id="Adapter-T01", sys="bank", classes=[
        ("", "interface", "PaymentProcessor", ["authorize(account : S.java.lang.String, amount : P.double): P.boolean", "capture(authId : S.java.lang.String)"]),
        ("", "class", "MainframeTerminal", ["-session: P.long", "sendRecord(record : S.java.lang.String): S.java.lang.String", "openSession(user : S.java.lang.String)"]),
        ("", "class", "MainframePaymentAdapter", ["-terminal: MainframeTerminal", "<<Create>> MainframePaymentAdapter(t : MainframeTerminal)", "authorize(account : S.java.lang.String, amount : P.double): P.boolean", "capture(authId : S.java.lang.String)", "-formatRecord(account : S.java.lang.String, amount : P.double): S.java.lang.String"]),
    ], rels=["PaymentProcessor <|.. MainframePaymentAdapter"],
        context=['PaymentProcessor "processor" <-- TransferService', 'AuditTrail "audit" <-- TransferService', 'AuditTrail "INSTANCE" <-- AuditTrail', 'S.java.lang.String "branch" <-- TransferService']),

    dict(id="Bridge-T01", sys="ide", classes=[
        ("", "abstract class", "Notification", ["#channel: NotificationChannel", "<<Create>> Notification(channel : NotificationChannel)", "notifyUser(text : S.java.lang.String)"]),
        ("", "class", "BuildFailedNotification", ["-buildId: P.int", "notifyUser(text : S.java.lang.String)"]),
        ("", "class", "UpdateAvailableNotification", ["-version: S.java.lang.String", "notifyUser(text : S.java.lang.String)"]),
        ("", "interface", "NotificationChannel", ["deliver(title : S.java.lang.String, body : S.java.lang.String)"]),
        ("", "class", "BalloonChannel", ["deliver(title : S.java.lang.String, body : S.java.lang.String)"]),
        ("", "class", "StatusBarChannel", ["-bar: StatusBar", "deliver(title : S.java.lang.String, body : S.java.lang.String)"]),
    ], rels=["Notification <|-- BuildFailedNotification", "Notification <|-- UpdateAvailableNotification", "NotificationChannel <|.. BalloonChannel", "NotificationChannel <|.. StatusBarChannel"],
        context=['StatusBar "messages" <-- MainWindow', 'S.java.lang.String "text" <-- StatusBar']),

    dict(id="Command-T01", sys="game", classes=[
        ("", "interface", "InputAction", ["execute(p : Player)"]),
        ("", "class", "JumpAction", ["-strength: P.int", "execute(p : Player)"]),
        ("", "class", "FireAction", ["-weapon: S.java.lang.String", "execute(p : Player)"]),
        ("", "class", "InputMapper", ["-bindings: S.java.util.HashMap", "bind(key : P.int, a : InputAction)", "keyPressed(key : P.int, p : Player)"]),
    ], rels=["InputAction <|.. JumpAction", "InputAction <|.. FireAction"],
        context=['Player "player" <-- GameLoop', 'InputMapper "input" <-- GameLoop', 'Entity <|-- Player', 'S.java.lang.String "name" <-- Player']),

    dict(id="Composite-T01", sys="ide", classes=[
        ("", "abstract class", "WorkspaceItem", ["#name: S.java.lang.String", "#parent: FolderItem", "getSize(): P.long", "getPath(): S.java.lang.String"]),
        ("", "class", "SourceFileItem", ["-lines: P.int", "getSize(): P.long"]),
        ("", "class", "FolderItem", ["-items: S.java.util.ArrayList", "addItem(i : WorkspaceItem)", "removeItem(i : WorkspaceItem)", "getItems(): WorkspaceItem", "getSize(): P.long"]),
    ], rels=["WorkspaceItem <|-- SourceFileItem", "WorkspaceItem <|-- FolderItem"],
        context=['FolderItem "root" <-- ProjectExplorer', 'ExplorerListener "listener" <-- ProjectExplorer']),

    dict(id="Decorator-T01", sys="bank", classes=[
        ("", "interface", "Account", ["getBalance(): P.double", "withdraw(amount : P.double)"]),
        ("", "class", "BasicAccount", ["-balance: P.double", "getBalance(): P.double", "withdraw(amount : P.double)"]),
        ("", "abstract class", "AccountFeature", ["#wrapped: Account", "<<Create>> AccountFeature(wrapped : Account)", "getBalance(): P.double", "withdraw(amount : P.double)"]),
        ("", "class", "OverdraftProtection", ["-limit: P.double", "withdraw(amount : P.double)"]),
        ("", "class", "InterestBearing", ["-rate: P.double", "getBalance(): P.double"]),
    ], rels=["Account <|.. BasicAccount", "Account <|.. AccountFeature", "AccountFeature <|-- OverdraftProtection", "AccountFeature <|-- InterestBearing"],
        context=['Account "accounts 0..*" <-- Customer', 'S.java.lang.String "id" <-- Customer']),

    dict(id="Facade-T01", sys="ide", classes=[
        ("", "class", "BuildCoordinator", ["-compiler: SourceCompiler", "-linker: ArtifactLinker", "-packager: JarPackager", "-tests: TestRunner", "buildAll(project : Project): P.boolean"]),
        ("", "class", "SourceCompiler", ["compile(files : S.java.io.File): P.int"]),
        ("", "class", "ArtifactLinker", ["link(objects : S.java.io.File): S.java.io.File"]),
        ("", "class", "JarPackager", ["-manifest: S.java.util.Map", "pack(dir : S.java.io.File, out : S.java.io.File)"]),
        ("", "class", "TestRunner", ["runAll(classes : S.java.io.File): P.int"]),
    ], rels=[], context=['BuildCoordinator "builder" <-- BuildAction', 'ProjectAction <|-- BuildAction']),

    dict(id="Iterator-T01", sys="bank", classes=[
        ("", "class", "TransactionHistory", ["-entries: Transaction [*]", "-size: P.int", "append(t : Transaction)", "iterator(): S.java.util.Iterator"]),
        ("", "class", "HistoryIterator", ["-history: TransactionHistory", "-index: P.int", "hasNext(): P.boolean", "next(): S.java.lang.Object", "remove()"]),
    ], rels=["S.java.util.Iterator <|.. HistoryIterator"],
        context=['TransactionHistory "history" <-- StatementPrinter', 'S.java.lang.String "currency" <-- Transaction']),

    dict(id="Observer-T01", sys="game", classes=[
        ("", "interface", "ScoreListener", ["scoreChanged(player : S.java.lang.String, score : P.int)"]),
        ("", "class", "ScoreBoard", ["-scores: S.java.util.HashMap", "-listeners: S.java.util.Vector", "addScoreListener(l : ScoreListener)", "removeScoreListener(l : ScoreListener)", "addPoints(player : S.java.lang.String, n : P.int)", "-notifyListeners(player : S.java.lang.String)"]),
        ("", "class", "HudScoreView", ["scoreChanged(player : S.java.lang.String, score : P.int)"]),
        ("", "class", "AchievementTracker", ["-unlocked: S.java.util.HashSet", "scoreChanged(player : S.java.lang.String, score : P.int)"]),
    ], rels=["ScoreListener <|.. HudScoreView", "ScoreListener <|.. AchievementTracker"],
        context=['ScoreBoard "board" <-- GameSession', 'GameClock "clock" <-- GameSession']),

    dict(id="Proxy-T01", sys="ide", classes=[
        ("", "interface", "SymbolIndex", ["find(name : S.java.lang.String): Symbol", "refresh()"]),
        ("", "class", "DiskSymbolIndex", ["-indexFile: S.java.io.File", "find(name : S.java.lang.String): Symbol", "refresh()"]),
        ("", "class", "CachingSymbolIndex", ["-target: DiskSymbolIndex", "-cache: S.java.util.HashMap", "find(name : S.java.lang.String): Symbol", "refresh()"]),
    ], rels=["SymbolIndex <|.. DiskSymbolIndex", "SymbolIndex <|.. CachingSymbolIndex"],
        context=['SymbolIndex "index" <-- CompletionEngine', 'CompletionEngine "ENGINE" <-- CompletionEngine']),

    dict(id="Singleton-T01", sys="bank", classes=[
        ("", "class", "RateTable", ["{const} SHARED: RateTable", "-rates: S.java.util.Hashtable", "-<<Create>> RateTable()", "lookup(currency : S.java.lang.String): P.double", "update(currency : S.java.lang.String, rate : P.double)"]),
    ], rels=[], context=['RateTable "rates" <-- CurrencyConverter', 'Converter <|.. CurrencyConverter', 'Converter "delegate" <-- CachedConverter', 'Converter <|.. CachedConverter']),

    dict(id="State-T01", sys="game", classes=[
        ("", "class", "GameContext", ["-current: GameMode", "setMode(m : GameMode)", "update(dt : P.double)", "handleKey(key : P.int)"]),
        ("", "interface", "GameMode", ["update(ctx : GameContext, dt : P.double)", "handleKey(ctx : GameContext, key : P.int)"]),
        ("", "class", "MenuMode", ["-selected: P.int", "update(ctx : GameContext, dt : P.double)", "handleKey(ctx : GameContext, key : P.int)"]),
        ("", "class", "PlayingMode", ["update(ctx : GameContext, dt : P.double)", "handleKey(ctx : GameContext, key : P.int)"]),
        ("", "class", "PausedMode", ["update(ctx : GameContext, dt : P.double)", "handleKey(ctx : GameContext, key : P.int)"]),
    ], rels=["GameMode <|.. MenuMode", "GameMode <|.. PlayingMode", "GameMode <|.. PausedMode"],
        context=['GameContext "context" <-- MainLoop', 'Renderer "renderer" <-- MainLoop']),

    dict(id="Strategy-T01", sys="ide", classes=[
        ("", "class", "CodeFormatter", ["-style: IndentationStyle", "setStyle(s : IndentationStyle)", "format(source : S.java.lang.String): S.java.lang.String"]),
        ("", "interface", "IndentationStyle", ["indent(line : S.java.lang.String, depth : P.int): S.java.lang.String"]),
        ("", "class", "TabIndentation", ["indent(line : S.java.lang.String, depth : P.int): S.java.lang.String"]),
        ("", "class", "SpaceIndentation", ["-width: P.int", "indent(line : S.java.lang.String, depth : P.int): S.java.lang.String"]),
    ], rels=["IndentationStyle <|.. TabIndentation", "IndentationStyle <|.. SpaceIndentation"],
        context=['CodeFormatter "formatter" <-- FormatAction', 'ProjectAction <|-- FormatAction']),

    dict(id="Template Method-T01", sys="bank", classes=[
        ("", "abstract class", "LoanProcessor", ["process(app : Application): P.boolean", "#checkCredit(app : Application): P.boolean", "#computeRate(app : Application): P.double", "#archive(app : Application)"]),
        ("", "class", "MortgageProcessor", ["#checkCredit(app : Application): P.boolean", "#computeRate(app : Application): P.double"]),
        ("", "class", "CarLoanProcessor", ["#checkCredit(app : Application): P.boolean", "#computeRate(app : Application): P.double"]),
    ], rels=["LoanProcessor <|-- MortgageProcessor", "LoanProcessor <|-- CarLoanProcessor"],
        context=['Applicant "applicant" <-- Application', 'S.java.lang.String "ssn" <-- Applicant']),

    dict(id="Visitor-T01", sys="ide", classes=[
        ("", "interface", "AstVisitor", ["visitClass(n : ClassDecl)", "visitMethod(n : MethodDecl)", "visitField(n : FieldDecl)"]),
        ("", "class", "UnusedMemberFinder", ["-unused: S.java.util.ArrayList", "visitClass(n : ClassDecl)", "visitMethod(n : MethodDecl)", "visitField(n : FieldDecl)"]),
        ("", "class", "ComplexityMetrics", ["-total: P.int", "visitClass(n : ClassDecl)", "visitMethod(n : MethodDecl)", "visitField(n : FieldDecl)"]),
        ("", "abstract class", "AstNode", ["#line: P.int", "accept(v : AstVisitor)"]),
        ("", "class", "ClassDecl", ["-members: S.java.util.ArrayList", "accept(v : AstVisitor)"]),
        ("", "class", "MethodDecl", ["-body: S.java.lang.String", "accept(v : AstVisitor)"]),
        ("", "class", "FieldDecl", ["-type: S.java.lang.String", "accept(v : AstVisitor)"]),
    ], rels=["AstVisitor <|.. UnusedMemberFinder", "AstVisitor <|.. ComplexityMetrics", "AstNode <|-- ClassDecl", "AstNode <|-- MethodDecl", "AstNode <|-- FieldDecl"],
        context=['AstNode "root" <-- SourceParser', 'Lexer "lexer" <-- SourceParser']),
]

FIELD_RE = re.compile(r'^[#+~-]?(\{\w+\}\s*)*[#+~-]?(?P<name>\w+):\s*(?P<type>[\w.]+)(?P<arr>\s*\[\*\])?$')


def expand(text: str, alias: str) -> str:
    return re.sub(r'\bP\.', "JavaPrimitiveTypes.", re.sub(r'\bS\.', alias + ".", text))


def render(spec: dict, annotated: bool) -> str:
    name, alias, pkgs = SYSTEMS[spec["sys"]]
    lines = ["@startuml"]
    if annotated:
        lines.append(f"'Design pattern {spec['id'].rsplit('-', 1)[0]}")
    lines.append(f'package "{name}" as {alias} {{')
    for depth, p in enumerate(pkgs, 1):
        lines.append("\t" * depth + f"package {p} {{")
    ind = "\t" * (len(pkgs) + 1)
    assoc = []
    for role, kind, cname, members in spec["classes"]:
        if annotated:
            lines.append(f"{ind}'DP role: {role}")
        lines.append(f"{ind}{kind} {cname} {{")
        for m in members:
            m = expand(m, alias)
            lines.append(f"{ind}\t{m}")
            f = FIELD_RE.match(m)
            if f and "(" not in m:                     # one association line per field, as Papyrus exports them
                label = f.group("name") + (" 0..*" if f.group("arr") else "")
                assoc.append(f'{f.group("type")} "{label}" <-- {cname}')
        lines.append(f"{ind}}}")
    lines += [ind + expand(r, alias) for r in spec["rels"]]
    lines += [ind + a for a in assoc]
    lines += [ind + expand(r, alias) for r in spec.get("extra", []) + spec.get("context", [])]
    for depth in range(len(pkgs), 0, -1):
        lines.append("\t" * depth + "}")
    lines += ["}", "@enduml", ""]
    return "\n".join(lines)


def fingerprint(text: str) -> str:
    return hashlib.sha256("\n".join(l.strip() for l in text.splitlines()
                                     if l.strip() and not l.strip().startswith("'")).encode()).hexdigest()


def generated_specs(counts: dict, domains: dict, prefix: str, test: bool) -> list[dict]:
    """Deterministic: seed = pattern + split + index; a structurally identical model is re-drawn with a new seed."""
    specs, seen, names = [], set(), list(domains)
    for pattern, n in counts.items():
        k, attempt = 0, 0
        while k < n:
            rng = random.Random(f"{pattern}|{prefix}|{k}|{attempt}")
            dom = names[(k + hash_str(pattern)) % len(names)]
            spec = generate(pattern, rng, dom, domains[dom], test)
            spec["id"] = f"{pattern}-{prefix}{k + 1:02d}"
            fp = fingerprint(render(spec, annotated=False))
            if fp in seen:
                attempt += 1
                continue
            seen.add(fp)
            specs.append(spec)
            k, attempt = k + 1, 0
    return specs


def hash_str(s: str) -> int:
    return int(hashlib.md5(s.encode()).hexdigest(), 16)


def main():
    focus = lambda counts: {p: n for p, n in counts.items() if p in FOCUS}
    in_focus = lambda specs: [sp for sp in specs if sp["id"].rsplit("-", 1)[0] in FOCUS and sp["id"] not in EXCLUDED]
    for old in (ROOT / "knowledge_base").glob("*-G[0-9][0-9].puml"):   # regenerate from scratch
        old.unlink()
    jobs = [("knowledge_base", in_focus(KB), True),
            ("knowledge_base", in_focus(generated_specs(focus(N_GENERATED_KB), KB_DOMAINS, "G", False)), True)]
    if WRITE_SYNTHETIC_TEST:
        for old in (ROOT / "test").glob("*-H[0-9][0-9].puml"):
            old.unlink()
        jobs += [("test", generated_specs(N_SYNTHETIC_TEST, TEST_DOMAINS, "H", True), False)]
    for folder, specs, annotated in jobs:
        out = ROOT / folder
        out.mkdir(exist_ok=True)
        for spec in specs:
            (out / f"{spec['id']}.puml").write_text(render(spec, annotated), encoding="utf-8")
        print(f"{folder}: {len(specs)} files")


if __name__ == "__main__":
    main()
