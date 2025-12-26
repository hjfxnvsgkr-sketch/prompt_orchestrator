import Foundation
import StoreKit

@main
struct StoreKitEntitlementsCLI {
    static let studioMonthly = "com.metacortexstudio.promptorchestrator.studio.monthly"
    static let studioYearly = "com.metacortexstudio.promptorchestrator.studio.yearly"
    static let studioProductIds: Set<String> = [studioMonthly, studioYearly]

    struct ActionJSON: Codable {
        let ok: Bool
        let message: String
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

    static func emit(ok: Bool, message: String, active: Set<String>) {
        let plan = active.isEmpty ? "core" : "studio"
        let payload = ActionJSON(
            ok: ok,
            message: message,
            plan: plan,
            checked_product_ids: Array(studioProductIds).sorted(),
            active_product_ids: Array(active).sorted(),
            ts_utc: isoUTCNow(),
            source: "storekit"
        )
        do {
            let data = try JSONEncoder().encode(payload)
            FileHandle.standardOutput.write(data)
        } catch {
            let fallback = "{\"ok\":false,\"message\":\"StoreKit output encoding failed.\",\"plan\":\"core\",\"checked_product_ids\":[],\"active_product_ids\":[],\"ts_utc\":\"\(isoUTCNow())\",\"source\":\"storekit\"}"
            if let data = fallback.data(using: .utf8) {
                FileHandle.standardOutput.write(data)
            }
        }
    }

    static func emitError(_ prefix: String, error: Error?) {
        let detail = error?.localizedDescription ?? "Unknown error."
        emit(ok: false, message: "\(prefix) \(detail)", active: [])
        if let error = error {
            let message = "[storekit_entitlements] error: \(error)\n"
            if let errData = message.data(using: .utf8) {
                FileHandle.standardError.write(errData)
            }
        }
    }

    static func main() async {
        let args = Array(CommandLine.arguments.dropFirst())
        let action = args.first?.lowercased() ?? "refresh"
        switch action {
        case "restore":
            await handleRestore()
        case "purchase":
            let productId = args.dropFirst().first
            await handlePurchase(productId)
        case "refresh":
            fallthrough
        default:
            await handleRefresh()
        }
    }

    static func handleRefresh() async {
        do {
            let active = try await activeStudioEntitlements()
            let message = active.isEmpty ? "No active Studio subscription found." : "Studio subscription active."
            emit(ok: true, message: message, active: active)
        } catch {
            emitError("Failed to fetch entitlements.", error: error)
        }
    }

    static func handleRestore() async {
        do {
            try await AppStore.sync()
            let active = try await activeStudioEntitlements()
            let message = active.isEmpty
                ? "Restore complete: no active Studio subscription found."
                : "Restore complete: Studio subscription active."
            emit(ok: true, message: message, active: active)
        } catch {
            emitError("Restore failed.", error: error)
        }
    }

    static func handlePurchase(_ productId: String?) async {
        guard let productId, !productId.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
            emit(ok: false, message: "Missing product_id for purchase.", active: [])
            return
        }
        do {
            let products = try await Product.products(for: [productId])
            guard let product = products.first else {
                emit(ok: false, message: "Product not found: \(productId).", active: [])
                return
            }
            let result = try await product.purchase()
            switch result {
            case .success(let verification):
                switch verification {
                case .verified(let transaction):
                    await transaction.finish()
                    let active = try await activeStudioEntitlements()
                    let message = active.isEmpty
                        ? "Purchase completed, but no active Studio entitlement found yet."
                        : "Purchase successful: Studio subscription active."
                    emit(ok: !active.isEmpty, message: message, active: active)
                case .unverified(_, let error):
                    emit(ok: false, message: "Purchase could not be verified: \(error.localizedDescription)", active: [])
                }
            case .userCancelled:
                emit(ok: false, message: "Purchase cancelled by user.", active: [])
            case .pending:
                emit(ok: false, message: "Purchase pending approval.", active: [])
            @unknown default:
                emit(ok: false, message: "Purchase failed with an unknown result.", active: [])
            }
        } catch {
            emitError("Purchase failed.", error: error)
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
