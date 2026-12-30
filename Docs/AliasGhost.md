# ALIAS - ghost for native apps

Add the repository root with **File → Add Package Dependencies → Add Local** in Xcode.
Link the **AliasGhost** product to your host target. The package supports iOS 16+
and macOS 13+ and requires no external dependencies. For sibling Swift packages
use `.package(name: "AliasGhost", path: "../mobile-dive")` and add
`.product(name: "AliasGhost", package: "AliasGhost")` to the target dependencies.

## Embed a native control menu

The host supplies visible controls with stable IDs. Use a selection to navigate
or open the host’s review flow. This example only previews a selection.

```swift
import AliasGhost
import SwiftUI

struct Destination: Identifiable {
    let id: String
    let title: String
}

struct PlatformTools: View {
    @State private var selected: Destination?
    let controls = [
        Destination(id: "calendar", title: "Calendar"),
        Destination(id: "mail", title: "Mail")
    ]

    var body: some View {
        GhostCommandMenu(controls, label: \.title) { selected = $0 }
            .sheet(item: $selected) { item in Text(item.title) }
    }
}
```

For a custom interface, use `Ghost.matches(controls, for: request, label: \.title)`
to rank search results or `Ghost.shortlist(controls, for: request, limit: 60, label: \.title)`
to fit a model context while retaining screen order. Matching uses English heuristics.
Neither method executes actions. Revalidate the current foreground screen, control
ID and host permissions at execution time.

## Calls and approval

`GhostApproval` formats a short display prompt with an ID. Keep the exact operation
and its full details in the host. A prompt is never proof of authorization.
Bind a human response to that pending operation, reject stale responses, and
discard pending requests on cancellation or loss of context. `GhostCallLine`
tracks unanswered questions and recognises session cancellation messages.

For the standalone iPhone experience, use `Link("Open ALIAS - ghost", destination: Ghost.appURL)`.
The app must be installed. The custom scheme only brings it forward. Never send
credentials or commands through the URL. Another app can register the same scheme.

The host package has no microphone, pairing, network extension or screen capture
permissions. The standalone iOS 27 app owns those capabilities and the model
runtime. Adding the package alone does not install the model or enable device control.

## Verification

Run `swift test` from the repository root. Run `make test` for the standalone
offline checks. The iOS preparation script stages this package beside the
existing speech and model dependencies.
