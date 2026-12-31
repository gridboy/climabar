import AppKit
struct Etat: Decodable {
    let ambiance: Int?
    let consigne: Double?
    let unite: String
    let marche: Bool?
    let mode, ventilation: Int?
    let erreur: String?
}
let app = NSApplication.shared
let item = NSStatusBar.system.statusItem(withLength: NSStatusItem.variableLength)
let menu = NSMenu()
item.menu = menu
@discardableResult func line(_ text:String) -> NSMenuItem {
    let row = NSMenuItem(title:text,action:nil,keyEquivalent:"")
    menu.addItem(row)
    return row
}
class Reader: NSObject, NSMenuDelegate {
    // Une seule commande à la fois, dans l'ordre des clics.
    let queue = DispatchQueue(label:"clim")
    @objc func refresh() { run([]) }
    // La télécommande a pu changer l'état depuis le dernier relevé.
    func menuWillOpen(_ menu:NSMenu) { refresh() }
    @objc func togglePower() { run(["power", power.state == .on ? "0" : "1"]) }
    @objc func choose(_ choice:NSMenuItem) { run([choice.representedObject as! String, String(choice.tag)]) }
    @objc func askAddress() {
        let alert = NSAlert(), field = NSTextField(frame:NSRect(x:0,y:0,width:220,height:24))
        alert.messageText = "Adresse IP de la clim"
        alert.informativeText = "Vous la trouverez dans l’interface de votre box."
        alert.addButton(withTitle:"Enregistrer")
        alert.addButton(withTitle:"Annuler")
        field.placeholderString = "192.168.1.50"
        field.stringValue = UserDefaults.standard.string(forKey:"ip") ?? ""
        field.setAccessibilityLabel(alert.messageText)
        alert.accessoryView = field
        alert.window.initialFirstResponder = field
        app.activate(ignoringOtherApps:true)
        guard alert.runModal() == .alertFirstButtonReturn else { return }
        UserDefaults.standard.set(field.stringValue.trimmingCharacters(in:.whitespaces),forKey:"ip")
        refresh()
    }
    func run(_ command:[String]) {
        guard let ip = UserDefaults.standard.string(forKey:"ip"), !ip.isEmpty else {
            show(nil,failure:"Renseignez l’adresse IP de la clim")
            return
        }
        status.title = command.isEmpty ? "Lecture en cours…" : "Réglage en cours…"
        let path = Bundle.main.path(forResource:"clim",ofType:"py")!
        queue.async {
            let result = execute([path,ip]+command)
            let etat = try? JSONDecoder().decode(Etat.self,from:Data(result.utf8))
            DispatchQueue.main.async { show(etat,failure:result) }
        }
    }
}
func execute(_ script:[String]) -> String {
    let places = [NSHomeDirectory()+"/.local/bin/uv","/opt/homebrew/bin/uv","/usr/local/bin/uv"]
    guard let uv = places.first(where:FileManager.default.isExecutableFile) else { return "uv introuvable : voir le README" }
    var result = "Aucune donnée"
    // Hors ligne d'abord ; le réseau ne sert qu'à installer les dépendances absentes du cache.
    for options in [["--offline"],[]] {
        let p = Process(), pipe = Pipe()
        p.executableURL = URL(fileURLWithPath:uv)
        p.arguments = ["run","--frozen"]+options+["--script"]+script
        p.currentDirectoryURL = FileManager.default.homeDirectoryForCurrentUser
        p.standardOutput = pipe
        p.standardError = pipe
        do { try p.run() } catch { return "Impossible de lancer uv" }
        let data = pipe.fileHandleForReading.readDataToEndOfFile()
        p.waitUntilExit()
        result = String(decoding:data,as:UTF8.self).split(separator:"\n").last.map(String.init) ?? result
        if p.terminationStatus == 0 { break }
    }
    return result
}
let reader = Reader()
menu.delegate = reader
func action(_ title:String,_ selector:Selector,_ key:String = "") -> NSMenuItem {
    let row = NSMenuItem(title:title,action:selector,keyEquivalent:key)
    row.target = reader
    return row
}
func submenu(_ command:String,_ choices:[(String,Int)]) -> NSMenuItem {
    let row = line("")
    row.submenu = NSMenu()
    for (label,value) in choices {
        let choice = action(label,#selector(Reader.choose))
        choice.representedObject = command
        choice.tag = value
        row.submenu!.addItem(choice)
    }
    return row
}
line("ClimaBar  ·  Réseau local")
menu.addItem(.separator())
let ambiance = line("")
let power = action("Marche",#selector(Reader.togglePower))
menu.addItem(power)
let mode = submenu("mode",[("Auto",0),("Froid",1),("Déshumidification",2),("Ventilation",3),("Chauffage",4)])
let consigne = submenu("temp",(16...30).map { ("\($0) °C",$0) })
let ventilation = submenu("fan",[("Auto",0),("1 (faible)",1),("2",2),("3 (moyenne)",3),("4",4),("5 (forte)",5)])
menu.addItem(.separator())
let status = line("Connexion…")
func select(_ row:NSMenuItem,_ name:String,_ value:Double?) {
    for choice in row.submenu!.items { choice.state = Double(choice.tag) == value ? .on : .off }
    row.title = name+"     "+(row.submenu!.items.first { $0.state == .on }?.title ?? value.map { "\($0)" } ?? "—")
}
func show(_ etat:Etat?,failure:String) {
    let room = etat?.ambiance.map { "\($0) \(etat!.unite)" }
    item.button?.title = " "+(room ?? "ClimaBar")
    ambiance.title = "Ambiance     "+(room ?? "—")
    power.state = etat?.marche == true ? .on : .off
    select(mode,"Mode",etat?.mode.map(Double.init))
    select(consigne,"Consigne",etat?.consigne)
    select(ventilation,"Vitesse",etat?.ventilation.map(Double.init))
    // Sans état connu, « Marche » pourrait faire l'inverse de l'intention.
    power.action = etat?.marche == nil ? nil : #selector(Reader.togglePower)
    status.title = etat == nil ? String(failure.prefix(75)) : etat!.erreur ?? "Relevé à "+DateFormatter.localizedString(from:Date(),dateStyle:.none,timeStyle:.medium)
}
show(nil,failure:"Connexion…")
menu.addItem(action("Actualiser",#selector(Reader.refresh),"r"))
menu.addItem(action("Adresse IP…",#selector(Reader.askAddress)))
menu.addItem(withTitle:"Quitter ClimaBar",action:#selector(NSApplication.terminate(_:)),keyEquivalent:"q")
item.button?.image = NSImage(systemSymbolName:"thermometer.medium",accessibilityDescription:"ClimaBar")
reader.refresh()
Timer.scheduledTimer(withTimeInterval:300,repeats:true){ _ in reader.refresh() }
app.run()
