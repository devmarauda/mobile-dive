#if canImport(SwiftUI)
import SwiftUI

public struct GhostMark: Shape {
    public init() {}

    public func path(in rect: CGRect) -> Path {
        var p = Path()
        p.move(to: CGPoint(x: 8, y: 85))
        p.addLine(to: CGPoint(x: 8, y: 45))
        p.addCurve(to: CGPoint(x: 92, y: 45), control1: CGPoint(x: 8, y: -11), control2: CGPoint(x: 92, y: -11))
        p.addLine(to: CGPoint(x: 92, y: 85))
        p.addQuadCurve(to: CGPoint(x: 80, y: 92), control: CGPoint(x: 92, y: 99))
        p.addLine(to: CGPoint(x: 70, y: 85))
        p.addQuadCurve(to: CGPoint(x: 60, y: 87), control: CGPoint(x: 65, y: 81))
        p.addQuadCurve(to: CGPoint(x: 40, y: 87), control: CGPoint(x: 50, y: 103))
        p.addQuadCurve(to: CGPoint(x: 30, y: 85), control: CGPoint(x: 35, y: 81))
        p.addLine(to: CGPoint(x: 20, y: 92))
        p.addQuadCurve(to: CGPoint(x: 8, y: 85), control: CGPoint(x: 8, y: 99))
        p.closeSubpath()
        for x in [30, 56] {
            p.addRoundedRect(in: CGRect(x: x, y: 36, width: 14, height: 24), cornerSize: CGSize(width: 7, height: 7))
        }
        return p.applying(CGAffineTransform(translationX: rect.minX, y: rect.minY)
            .scaledBy(x: rect.width / 100, y: rect.height / 100))
    }
}

public struct GhostWordmark: View {
    public init() {}
    public var body: some View {
        HStack(spacing: 6) {
            GhostMark().fill(style: FillStyle(eoFill: true)).frame(width: 18, height: 18).accessibilityHidden(true)
            Text(verbatim: Ghost.name).font(.headline).tracking(-0.3).lineLimit(1).minimumScaleFactor(0.72)
        }
    }
}

/// Host-provided controls only. Selection returns to the host for revalidation and consent.
public struct GhostCommandMenu<Control: Identifiable>: View {
    private let controls: [Control]
    private let label: (Control) -> String
    private let onSelect: (Control) -> Void
    @State private var request = ""

    public init(_ controls: [Control], label: @escaping (Control) -> String,
                onSelect: @escaping (Control) -> Void) {
        self.controls = controls
        self.label = label
        self.onSelect = onSelect
    }

    public var body: some View {
        VStack(alignment: .leading) {
            GhostWordmark()
            TextField("Find a control", text: $request).textFieldStyle(.roundedBorder)
            List(Ghost.matches(controls, for: request, label: label)) { control in
                Button { onSelect(control) } label: { Text(verbatim: label(control)) }
            }
        }
    }
}
#endif
