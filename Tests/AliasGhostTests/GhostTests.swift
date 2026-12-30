import XCTest
import AliasGhost

final class GhostTests: XCTestCase {
    func testApprovalAndCall() {
        let prompt = GhostApproval(["title": "Send?", "message": "One\nmessage"])
        XCTAssertEqual(prompt.text, "Send? One message")
        XCTAssertNotEqual(prompt.id, GhostApproval(["title": "Send?"]).id)
        var call = GhostCallLine()
        call.said("Send?", question: true)
        XCTAssertFalse(call.mayHangUp())
        call.moved()
        XCTAssertTrue(call.mayHangUp())
        XCTAssertTrue(GhostCallLine.takesBack(Data(#"{"type":"computer.confirm.cancel"}"#.utf8)))
        XCTAssertNil(Ghost.appURL.query)
    }

    func testSuggestions() {
        let items = ["Mailboxes", "Mail", "Notes", "Mail"]
        XCTAssertEqual(Ghost.matches(items, for: "Tap Mail", label: { $0 }), ["Mail", "Mail", "Mailboxes"])
        XCTAssertTrue(Ghost.matches(items, for: "Calendar", label: { $0 }).isEmpty)
        XCTAssertEqual(Ghost.matches(items, for: "", label: { $0 }), items)
    }

    func testScreenOrder() {
        let items = ["Maps", "Mailboxes", "Music", "Mail"]
        XCTAssertEqual(Ghost.shortlist(items, for: "Mail", limit: 2, label: { $0 }), ["Mailboxes", "Mail"])
        XCTAssertEqual(Ghost.shortlist(items, for: "", limit: 1, label: { $0 }), ["Maps"])
        XCTAssertTrue(Ghost.shortlist(items, for: "", limit: -1, label: { $0 }).isEmpty)
    }
}
