import Foundation
import StoreKit

@main
struct StoreKitEntitlementsCLI {
    static let studioMonthly = "com.metacortexstudio.promptorchestrator.studio.monthly"
    static let studioYearly = "com.metacortexstudio.promptorchestrator.studio.yearly"
    static let studioProductIds: Set<String> = [studioMonthly, studioYearly]

    struct EntitlementJSON: Codable {
        let plan: String
        let checked_product_ids: [String]
        let active_product_ids: [String]
        let ts_utc: String
        let source: String
    }

    static func isoUTCNow() -> String {
        let formatter = ISO8601DateFormatter()
        formatter.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
        return formatter.string(from: Date())
    }
    static func main() async {
        do {
            let active = try await activeStudioEntitlements()
            let plan = active.isEmpty ? "core" : "studio"
            let payload = EntitlementJSON(
                plan: plan,
                checked_product_ids: Array(studioProductIds).sorted(),
                active_product_ids: Array(active).sorted(),
                ts_utc: isoUTCNow(),
                source: "storekit2"
            )
            let data = try JSONEncoder().encode(payload)
            FileHandle.standardOutput.write(data)
        } catch {
            let payload = EntitlementJSON(
                plan: "core",
                checked_product_ids: Array(studioProductIds).sorted(),
                active_product_ids: [],
                ts_utc: isoUTCNow(),
                source: "storekit2"
            )
            if let data = try? JSONEncoder().encode(payload) {
                FileHandle.standardOutput.write(data)
            }
            let message = "[storekit_entitlements] error: \(error)\n"
            if let errData = message.data(using: .utf8) {
                FileHandle.standardError.write(errData)
            }
        }
    }

    static func activeStudioEntitlements() async throws -> Set<String> {
        var active: Set<String> = []
        let now = Date()

        for await result in Transaction.currentEntitlements {
            let transaction: Transaction
            switch result {
            case .verified(let verified):
                transaction = verified
            case .unverified(_, _):
                continue
            }

            guard studioProductIds.contains(transaction.productID) else { continue }
            if transaction.isUpgraded { continue }
            if transaction.revocationDate != nil { continue }
            if let expiration = transaction.expirationDate, expiration <= now { continue }

            active.insert(transaction.productID)
        }

        return active
    }
}
