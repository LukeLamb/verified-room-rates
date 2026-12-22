//! A small command-line door to the proven parking rules, so that another
//! program (the hotel's Python system) can ask them a question.
//!
//!   parking_shadow free LISTED HOLDS OFFERS   -> prints the free spaces, 0 to 4
//!   parking_shadow offer FREE [FREE ...]      -> prints "yes" or "no"
//!
//! The deciding is done by `parking::free_spaces` and `parking::can_offer`,
//! which are proven. Reading the arguments and printing are ordinary code,
//! written in Rattle's Rust dialect: proven memory-safe, with no contract.
//! Anything it cannot read makes it print "error" and exit with status 2.

use std::env;
use std::process;

fn number(text: &str) -> u8 {
    match text.parse::<u8>() {
        Ok(n) => n,
        Err(_) => {
            println!("error");
            process::exit(2)
        }
    }
}

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.len() == 5 && args[1] == "free" {
        let free = parking::free_spaces(number(&args[2]), number(&args[3]), number(&args[4]));
        println!("{}", free);
    } else if args.len() >= 3 && args[1] == "offer" {
        let mut nights: Vec<u8> = Vec::new();
        let mut i = 2;
        while i < args.len() {
            nights.push(number(&args[i]));
            i += 1;
        }
        if parking::can_offer(&nights) {
            println!("yes");
        } else {
            println!("no");
        }
    } else {
        println!("error");
        process::exit(2)
    }
}
