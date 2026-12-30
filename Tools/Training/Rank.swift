import Foundation
enum RouterVault { static func read() -> String? { nil } }

@main
enum Rank {
    // A reviewed example gives the desired label and competing visible labels.
    struct Example: Codable {
        let request, target: String
        let others: [String]

        func differences() -> [[Double]] {
            let query = MindList.words(request)
            let positive = Ghost.features(query, MindList.words(target))
            return others.map { zip(positive, Ghost.features(query, MindList.words($0))).map(-) }
        }
    }

    // Distinct tappable controls let us isolate the 60-row budget from
    // duplicate handling. Keep source order, including when scores tie.
    static func retained(_ labels: [String], query: [String], weights: [Double]?) -> [String] {
        let scores = labels.map { label -> Double in
            let words = MindList.words(label)
            if let weights {
                return zip(weights, Ghost.features(query, words)).map(*).reduce(0, +)
            }
            // Original four-character prefix rule, independent of the learned features.
            return Double(query.filter { token in words.contains { $0.hasPrefix(token.prefix(4)) } }.count)
        }
        let top = Set(labels.indices.sorted { (-scores[$0], $0) < (-scores[$1], $1) }.prefix(MindList.most))
        return labels.indices.filter(top.contains).map { labels[$0] }
    }

    static func evaluateMenus(_ weights: [Double]) {
        // Include neutral and adverse cases where textual precision is no help.
        let scenarios = [
            ("Prefix collision", "Tap Mail", "Mail", "Mailboxes"),
            ("Longer alternative", "Open Night Shift", "Night Shift", "Night Shift Schedule"),
            ("Partial request", "Open the privacy page", "Privacy & Security", "Private Relay"),
            ("Unrelated rows", "Show Bluetooth", "Bluetooth", "Account"),
            ("No lexical clue", "Go to pictures", "Photos", "Album"),
            ("Ambiguous shortcut", "Open Storage", "iPhone Storage Details", "Storage")
        ]
        print("Synthetic crowded menus • target recall@\(MindList.most) • counts of menus retaining target")
        print("Scenario | Prefix | App | Retrained | Menus")
        var total = [0, 0, 0, 0]
        for (scenario, request, target, distractor) in scenarios {
            let query = MindList.words(request)
            var counts = [0, 0, 0, 0]
            for size in [61, 80, 120] {
                for position in Set([0, 29, 59, 60, size - 1]).sorted() {
                    var labels = (1..<size).map { "\(distractor) \($0)" }
                    labels.insert(target, at: position)
                    let items = labels.enumerated().map { index, label -> ControlNames.Item in
                        let h = 1 / Double(size), top = Double(index) * h
                        return .init(label: label, x: 0.5, y: top + h / 2, left: 0, top: top, wide: 1, tall: h, touched: true)
                    }
                    let controls = ControlNames(ok: true, whole: true, upright: true, items: items)
                    let app = MindList(controls, for: request)?.rows.map(\.name) ?? []
                    precondition(app.count == MindList.most)
                    precondition(app == retained(labels, query: query, weights: Ghost.weights))
                    if retained(labels, query: query, weights: nil).contains(target) { counts[0] += 1 }
                    if app.contains(target) { counts[1] += 1 }
                    if retained(labels, query: query, weights: weights).contains(target) { counts[2] += 1 }
                    counts[3] += 1
                }
            }
            print(scenario, counts.map(String.init).joined(separator: " | "), separator: " | ")
            total = zip(total, counts).map(+)
        }
        print("Total | " + total.map(String.init).joined(separator: " | "))
        precondition(total[1] >= total[0], "App shortlist recall regressed against prefix baseline")
    }

    static func main() throws {
        var train = [Example]()
        for name in ["Auto Lock", "Reduce Motion", "Text Size", "Voice Control",
                     "Focus", "True Tone", "Battery Health", "Color Filters"] {
            let first = String(name.split(separator: " ")[0])
            for verb in ["Open", "Please show me", "Go to"] {
                train.append(Example(request: "\(verb) \(name)", target: name,
                    others: ["Other", first + "ing", name + " Options", "More " + name,
                             "Other " + first, name + "s"]))
            }
        }
        for path in CommandLine.arguments.dropFirst() {
            train += try JSONDecoder().decode([Example].self, from: Data(contentsOf: URL(fileURLWithPath: path)))
        }
        let pairs = train.flatMap { $0.differences() }
        var w = Array(repeating: 0.0, count: 4)
        // Pairwise logistic loss, with L2 regularization.
        for _ in 0..<500 {
            var gradient = w.map { -0.01 * $0 }
            for x in pairs {
                let margin = zip(w, x).map(*).reduce(0, +)
                for i in w.indices { gradient[i] += x[i] / (1 + exp(margin)) / Double(pairs.count) }
            }
            for i in w.indices { w[i] += 0.5 * gradient[i] }
        }
        print("Training pairs", pairs.count, "weights", w)
        let test = [
            Example(request: "Tap Mail", target: "Mail", others: ["Mailboxes", "Mail Accounts"]),
            Example(request: "Open Night Shift", target: "Night Shift", others: ["Night Shift Schedule", "Night"]),
            Example(request: "Show Bluetooth", target: "Bluetooth", others: ["Blue Light", "Bluetooth Devices"]),
            Example(request: "Open the privacy page", target: "Privacy & Security", others: ["Private Relay"]),
            Example(request: "Go to Storage", target: "iPhone Storage", others: ["Store"])
        ]
        for (name, weights) in [("Prefix", [1.0,0,0,0]), ("Retrained", w)] {
            let wins = test.filter { example in
                example.differences().allSatisfy { zip(weights, $0).map(*).reduce(0, +) > 0 }
            }
            print(name, "strict first place", wins.count, "/", test.count)
        }
        evaluateMenus(w)
    }
}
