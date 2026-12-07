use crate::types::{Batch, BatchRecipient};
use crate::storage::Storage;
use crate::utils::compute_totals;

pub fn process_batch(batch: Batch) {
    let recipients = batch.recipients;
    let storage = Storage::get();

    // Pre-compute totals for each batch
    let pre_computed_totals = compute_totals(&recipients);

    for (recipient, amount) in recipients {
        // Perform operations (e.g., transferring funds, updating balances)
        // using the pre-computed totals to reduce repeated storage reads
        storage.update_balance(recipient, amount);
    }
}

// New storage type to pre-compute totals for each batch
struct PreComputedTotals {
    batch_totals: HashMap<Batch, u64>,
}

impl PreComputedTotals {
    fn new(storage: &Storage) -> Self {
        let batch_totals = storage.get_batch_totals();
        Self { batch_totals }
    }

    fn get_total(&self, batch: &Batch) -> u64 {
        self.batch_totals.get(batch).unwrap_or(0)
    }
}
