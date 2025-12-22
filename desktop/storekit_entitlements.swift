import Foundation
import StoreKit

let studioProductId = "com.metacortexstudio.promptorchestrator.studio.monthly"

@main
struct StoreKitEntitlements {
    static func main() async {
        var active = false
        var errorMessage: String? = nil

        do {
            let now = Date()
            for await result in Transaction.currentEntitlements {
                switch result {
                case .verified(let transaction):
                    guard transaction.productID == studioProductId else { continue }
                    if transaction.isUpgraded { continue }
                    if transaction.revocationDate != nil { continue }
                    if let expiration = transaction.expirationDate, expiration < now { continue }
                    active = true
                case .unverified(_, _):
                    continue
                }
                if active {
                    break
                }
            }
        } catch {
            errorMessage = String(describing: error)
        }

        let plan = active ? "studio" : "core"
        let payload: [String: Any] = [
            "plan": plan,
            "active": active,
            "source": "storekit2",
            "product_id": studioProductId,
            "error": errorMessage ?? NSNull(),
        ]

        do {
            let data = try JSONSerialization.data(withJSONObject: payload, options: [])
            if let json = String(data: data, encoding: .utf8) {
                print(json)
            } else {
                print("{\"plan\":\"core\",\"active\":false,\"source\":\"storekit2\",\"product_id\":\"\(studioProductId)\",\"error\":\"encode_failed\"}")
            }
        } catch {
            print("{\"plan\":\"core\",\"active\":false,\"source\":\"storekit2\",\"product_id\":\"\(studioProductId)\",\"error\":\"encode_failed\"}")
        }
    }
}
