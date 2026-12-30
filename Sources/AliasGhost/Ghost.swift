import Foundation

/// Local control selection. A suggestion never grants permission to execute.
public enum Ghost {
    public static let name = "ALIAS - ghost"

    /// Foreground handoff only. No request, credentials, approval or session data.
    public static let appURL = URL(string: "alias-ghost://open")!

    /// Ranked suggestions for an explicit user choice, with stable ties.
    public static func matches<Item>(_ controls: [Item], for request: String,
                                     label: (Item) -> String) -> [Item] {
        let query = words(request)
        guard !query.isEmpty else {
            let text = request.trimmingCharacters(in: .whitespacesAndNewlines)
            return text.isEmpty ? controls : controls.filter { label($0).localizedCaseInsensitiveContains(text) }
        }
        let scores = controls.map { relevance(query, words(label($0))) }
        return scores.indices.filter { scores[$0] > 0 }
            .sorted { (-scores[$0], $0) < (-scores[$1], $1) }.map { controls[$0] }
    }

    /// Retain the most relevant controls in their original screen order.
    public static func shortlist<Item>(_ controls: [Item], for request: String,
                                       limit: Int = 60, label: (Item) -> String) -> [Item] {
        guard limit > 0 else { return [] }
        guard controls.count > limit else { return controls }
        let query = words(request)
        let scores = controls.map { relevance(query, words(label($0))) }
        let best = scores.indices.sorted { (-scores[$0], $0) < (-scores[$1], $1) }
        return best.prefix(limit).sorted().map { controls[$0] }
    }

    // Used only to fit a long menu into the model context. Never chooses a tap.
    static func features(_ request: [String], _ label: [String]) -> [Double] {
        guard !request.isEmpty, !label.isEmpty else { return [0, 0, 0, 0] }
        let exact = request.filter { label.contains($0) }.count
        let partial = request.filter { word in label.contains { $0.hasPrefix(word.prefix(4)) } }.count
        let phrase = label.count <= request.count && request.indices.contains {
            request[$0...].starts(with: label)
        }
        return [Double(partial), Double(exact), label.allSatisfy(request.contains) ? 1 : 0, phrase ? 1 : 0]
    }

    // Reproduce with Tools/Training/rank.sh
    static let weights: [Double] = [0.3651199305456699, 0.7315209805157492, 1.7122250120637654, 1.7122250120637654]
    static func relevance(_ request: [String], _ label: [String]) -> Double {
        zip(weights, features(request, label)).reduce(0) { $0 + $1.0 * $1.1 }
    }

    private static let small = Set("the a an to of my me i in on at for and is it this that please open show tap turn go with what how much many do does can you could take bring up get navigate switch back page pages screen tab settings setting section".split(separator: " ").map(String.init))
    public static func words(_ text: String) -> [String] {
        text.lowercased().split { !$0.isLetter && !$0.isNumber }.map(String.init).filter { !small.contains($0) }
    }
}
