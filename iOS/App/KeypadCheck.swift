import Foundation

/// The same normalized rectangles are used for drawing and scoring.
struct KeypadCheck {
    static let keys = [6, 1, 8]
    static func spot(_ column: Int, _ row: Int) -> CGRect {
        CGRect(x: 0.08 + 0.3 * Double(column), y: 0.4 + 0.12 * Double(row), width: 0.24, height: 0.1)
    }

    private var count = 0, hits = 0
    private var seconds = 0.0

    mutating func record(_ point: CGPoint?, elapsed: Double) {
        guard count < Self.keys.count else { return }
        let index = Self.keys[count] - 1
        if let point, Self.spot(index % 3, index / 3).contains(point) { hits += 1 }
        count += 1
        seconds += elapsed
    }

    var finished: Bool { count == Self.keys.count }

    var result: String {
        let average = (seconds / Double(max(1, count))).formatted(.number.precision(.fractionLength(1)))
        return "\(hits) of \(count) keys · \(average) s per key"
    }
}
