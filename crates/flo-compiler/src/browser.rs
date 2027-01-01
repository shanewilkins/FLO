//! Single-instance browser probe. Host writes UTF-8 before calling run.
//! Copy the JSON bytes immediately, before reusing the instance.
use std::cell::RefCell;
thread_local! {
 static INPUT:RefCell<Vec<u8>>=RefCell::new(vec![0;1_000_000]);
 static OUTPUT:RefCell<Vec<u8>>=const {RefCell::new(Vec::new())};
}
#[unsafe(no_mangle)]
pub extern "C" fn input() -> *mut u8 {
    INPUT.with_borrow_mut(|buf| buf.as_mut_ptr())
}
#[unsafe(no_mangle)]
pub extern "C" fn run(len: usize) -> usize {
    INPUT.with_borrow(|buf| {
        let Some(text) = buf.get(..len).and_then(|v| std::str::from_utf8(v).ok()) else {
            return 0;
        };
        let observation = crate::observe(&crate::compile("browser.flo", text));
        OUTPUT.with_borrow_mut(|out| {
            *out = observation.to_string().into_bytes();
            out.len()
        })
    })
}
#[unsafe(no_mangle)]
pub extern "C" fn output() -> *const u8 {
    OUTPUT.with_borrow(|buf| buf.as_ptr())
}
