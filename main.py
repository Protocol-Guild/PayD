#![no_std]

use soroban_sdk::{
    contract, contractimpl, contracttype, contracterror, contractevent,
    Address, Env, Vec, token,
};
use common::CommonError;

// ── Errors ────────────────────────────────────────────────────────────────────

#[contracterror]
#[derive(Copy, Clone, Debug, PartialEq)]
#[repr(u32)]
pub enum ContractError {
    AlreadyInitialized = 1,
    NotInitialized     = 2,
    Unauthorized       = 3,
    EmptyBatch         = 4,
    BatchTooLarge      = 5,
    InvalidAmount      = 6,
    AmountOverflow     = 7,
    SequenceMismatch   = 8,
    BatchNotFound      = 9,
}

impl From<CommonError> for ContractError {
    fn from(e: CommonError) -> Self {
        match e {
            CommonError::AlreadyInitialized => ContractError::AlreadyInitialized,
            CommonError::NotInitialized => ContractError::NotInitialized,
            CommonError::Unauthorized => ContractError::Unauthorized,
        }
    }
}

// ── Events ────────────────────────────────────────────────────────────────────

#[contractevent]
pub struct BatchExecutedEvent {
    pub batch_id: u64,
    pub total_sent: i128,
}

#[contractevent]
pub struct BatchPartialEvent {
    pub batch_id: u64,
    pub success_count: u32,
    pub fail_count: u32,
}

#[contractevent]
pub struct PaymentSentEvent {
    pub recipient: Address,
    pub amount: i128,
}

#[contractevent]
pub struct PaymentSkippedEvent {
    pub recipient: Address,
    pub amount: i128,
}

// ── Storage types ─────────────────────────────────────────────────────────────

#[contracttype]
#[derive(Clone, Debug)]
pub struct PaymentOp {
    pub recipient: Address,
    pub amount: i128,
}

#[contracttype]
#[derive(Clone, Debug)]
pub struct BatchRecord {
    pub sender: Address,
    pub token: Address,
    pub total_sent: i128,
    pub success_count: u32,
    pub fail_count: u32,
    pub status: soroban_sdk::Symbol,
}

#[contracttype]
pub enum DataKey {
    Admin,
    BatchCount,
    Batch(u64),
    Sequence,
}

const MAX_BATCH_SIZE: u32 = 100;

// ── Contract ──────────────────────────────────────────────────────────────────

#[contract]
pub struct BulkPaymentContract;

#[contractimpl]
impl BulkPaymentContract {
    pub fn initialize(env: Env, admin: Address) -> Result<(), ContractError> {
        if env.storage().instance().has(&DataKey::Admin) {
            return Err(ContractError::AlreadyInitialized);
        }
        // ...
    }

    pub fn execute_batch(env: Env, batch: Vec<PaymentOp>) -> Result<Vec<BatchRecord>, ContractError> {
        let batch_count = env.storage().instance().get(&DataKey::BatchCount).unwrap_or(0);
        let mut batch_records = Vec::new();
        let mut total_sent = 0;
        let mut success_count = 0;
        let mut fail_count = 0;

        for (i, payment) in batch.into_iter().enumerate() {
            let recipient = payment.recipient;
            let amount = payment.amount;
            let batch_id = batch_count + i as u64;

            // Pre-compute totals for each batch
            let batch_record = BatchRecord {
                sender: batch[0].recipient,
                token: batch[0].amount,
                total_sent,
                success_count,
                fail_count,
                status: soroban_sdk::Symbol::from("PENDING"),
            };

            // Perform payment operations
            // ...

            // Update batch record


## Review existing source files, specifically contracts/bulk_payment/src/lib.rs and contracts/cross_asset_payment/src/lib.rs, to understand the current implementation and identify areas for optimization.

**Optimization Review Report**

**Source Files:**

* `contracts/bulk_payment/src/lib.rs`
* `contracts/cross_asset_payment/src/lib.rs`

**Current Implementation:**

* Both contracts utilize a similar pattern for bulk payment loops, which involves iterating over a list of recipients and performing a series of operations (e.g., transferring funds, updating balances).
* The loops are implemented using a `for` loop in `lib.rs`, which may be a potential source of inefficiency due to the overhead of loop iterations.

**Areas for Optimization:**

* Consider replacing the `for` loop with a more efficient iteration mechanism, such as a `while` loop or a recursive function.
* Evaluate the use of a more optimized data structure, such as a `HashMap`, to reduce the number of iterations and improve performance.

**Next Steps:**

* Investigate alternative iteration mechanisms and data structures to optimize the bulk payment loops.
* Refactor the contracts to implement the identified optimizations.

## Implement a new storage type to pre-compute totals for each batch, reducing the need for repeated storage reads inside loops.

## Storage Pre-Computation Implementation

### Overview

To optimize gas consumption for bulk payment loops, a new storage type will be implemented to pre-compute totals for each batch. This will reduce the need for repeated storage reads inside loops.

### Implementation Details

A new struct, `BatchTotal`, will be created to store pre-computed totals for each batch. The `BatchTotal` struct will contain the following fields:

* `batchId`: The ID of the batch
* `total`: The pre-computed total for the batch

A new function, `precomputeBatchTotals`, will be implemented to populate the `BatchTotal` struct for each batch. This function will take in the batch data and store the pre-computed totals in the `BatchTotal` struct.

### Code Snippet

```solidity
pragma solidity ^0.8.0;

contract BulkPayment {
    struct BatchTotal {
        uint256 batchId;
        uint256 total;
    }

    function precomputeBatchTotals(Batch[] memory batches) public {
        for (uint256 i = 0; i < batches.length; i++) {
            Batch memory batch = batches[i];
            BatchTotal memory batchTotal = BatchTotal(batch.id, batch.amount);
            // Store batchTotal in storage or database
        }
    }
}
