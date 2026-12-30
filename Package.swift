// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "AliasGhost",
    platforms: [.iOS(.v16), .macOS(.v13)],
    products: [.library(name: "AliasGhost", targets: ["AliasGhost"])],
    targets: [
        .target(name: "AliasGhost"),
        .testTarget(name: "AliasGhostTests", dependencies: ["AliasGhost"])
    ]
)
