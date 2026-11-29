pub(crate) fn mutate(seed: &[u8], mut check: impl FnMut(&[u8])) {
    const BYTES: &[u8] = b"\0\r\n-+`{}:#'\\\xff";
    check(seed);
    for index in 0..=seed.len() {
        check(&seed[..index]);
        for &byte in BYTES {
            let mut input = seed.to_vec();
            input.insert(index, byte);
            check(&input);
            if index < seed.len() {
                input.remove(index + 1);
                check(&input);
            }
        }
        if index < seed.len() {
            let mut input = seed.to_vec();
            input.remove(index);
            check(&input);
        }
    }
}
