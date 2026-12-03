#![forbid(unsafe_code)]
//! Independent Stage 4 Rust exact-integer/rational verifier for AOD Manual Volume II (Matter I: 1-118).
//!
//! Zero external crates, zero `unsafe`, and zero IEEE-754 floating-point types or literals.
//! Independently recomputes and audits all 118 primary element rows, primitive support polynomials,
//! Choice M1-Shell harmonic tiers, Coord-0 Gamma_m enclosures, companion nuclides, reaction balances,
//! and RC-052 multi-shell FRG/Awareness invariants against the committed CSV manifests.

use std::collections::BTreeMap;
use std::env;
use std::fs;
use std::path::{Path, PathBuf};

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
struct Rat {
    num: i128,
    den: i128,
}

fn gcd_u128(mut a: u128, mut b: u128) -> u128 {
    while b != 0 {
        let r = a % b;
        a = b;
        b = r;
    }
    a
}

impl Rat {
    fn new(num: i128, den: i128) -> Result<Self, String> {
        if den == 0 {
            return Err("zero denominator in Rat".to_string());
        }
        if num == 0 {
            return Ok(Self { num: 0, den: 1 });
        }
        let sign = if (num < 0) ^ (den < 0) { -1i128 } else { 1i128 };
        let an = num.unsigned_abs();
        let ad = den.unsigned_abs();
        let g = gcd_u128(an, ad);
        Ok(Self {
            num: sign * ((an / g) as i128),
            den: (ad / g) as i128,
        })
    }

    fn from_int(n: i128) -> Self {
        Self { num: n, den: 1 }
    }

    fn add(self, rhs: Self) -> Result<Self, String> {
        Self::new(self.num * rhs.den + rhs.num * self.den, self.den * rhs.den)
    }

    fn sub(self, rhs: Self) -> Result<Self, String> {
        Self::new(self.num * rhs.den - rhs.num * self.den, self.den * rhs.den)
    }

    fn mul(self, rhs: Self) -> Result<Self, String> {
        Self::new(self.num * rhs.num, self.den * rhs.den)
    }

    fn div(self, rhs: Self) -> Result<Self, String> {
        if rhs.num == 0 {
            return Err("division by zero Rat".to_string());
        }
        Self::new(self.num * rhs.den, self.den * rhs.num)
    }

    fn neg(self) -> Self {
        Self {
            num: -self.num,
            den: self.den,
        }
    }

    fn render(self) -> String {
        format!("{}/{}", self.num, self.den)
    }

    fn render_int_or_rat(self) -> String {
        if self.den == 1 {
            format!("{}", self.num)
        } else {
            self.render()
        }
    }
}

fn parse_csv_line(line: &str) -> Vec<String> {
    let mut fields = Vec::new();
    let mut cur = String::new();
    let mut in_quotes = false;
    let mut chars = line.chars().peekable();
    while let Some(ch) = chars.next() {
        if in_quotes {
            if ch == '"' {
                if chars.peek() == Some(&'"') {
                    cur.push('"');
                    chars.next();
                } else {
                    in_quotes = false;
                }
            } else {
                cur.push(ch);
            }
        } else if ch == '"' {
            in_quotes = true;
        } else if ch == ',' {
            fields.push(cur.clone());
            cur.clear();
        } else {
            cur.push(ch);
        }
    }
    fields.push(cur);
    fields
}

fn read_csv_maps(path: &Path) -> Result<Vec<BTreeMap<String, String>>, String> {
    let raw = fs::read_to_string(path)
        .map_err(|e| format!("failed reading {}: {}", path.display(), e))?;
    let mut lines = raw.lines();
    let header_line = lines
        .next()
        .ok_or_else(|| format!("empty CSV: {}", path.display()))?;
    let headers = parse_csv_line(header_line);
    let mut rows = Vec::new();
    for (idx, line) in lines.enumerate() {
        if line.trim().is_empty() {
            continue;
        }
        let vals = parse_csv_line(line);
        if vals.len() != headers.len() {
            return Err(format!(
                "{} row {} column count {} != header {}",
                path.display(),
                idx + 2,
                vals.len(),
                headers.len()
            ));
        }
        let mut m = BTreeMap::new();
        for (h, v) in headers.iter().zip(vals.into_iter()) {
            m.insert(h.clone(), v);
        }
        rows.push(m);
    }
    Ok(rows)
}

fn req_i128(row: &BTreeMap<String, String>, key: &str) -> Result<i128, String> {
    let s = row
        .get(key)
        .ok_or_else(|| format!("missing CSV column {}", key))?;
    s.parse::<i128>()
        .map_err(|e| format!("invalid integer in column {}={:?}: {}", key, s, e))
}

fn req_str<'a>(row: &'a BTreeMap<String, String>, key: &str) -> Result<&'a str, String> {
    row.get(key)
        .map(|s| s.as_str())
        .ok_or_else(|| format!("missing CSV column {}", key))
}

fn parse_tuple3(s: &str) -> Result<(i128, i128, i128), String> {
    let trimmed = s.trim();
    if !trimmed.starts_with('(') || !trimmed.ends_with(')') {
        return Err(format!("expected (a,b,c) tuple, got {:?}", s));
    }
    let parts: Vec<&str> = trimmed[1..trimmed.len() - 1].split(',').collect();
    if parts.len() != 3 {
        return Err(format!("expected 3 tuple items, got {:?}", s));
    }
    let a = parts[0]
        .trim()
        .parse::<i128>()
        .map_err(|e| e.to_string())?;
    let b = parts[1]
        .trim()
        .parse::<i128>()
        .map_err(|e| e.to_string())?;
    let c = parts[2]
        .trim()
        .parse::<i128>()
        .map_err(|e| e.to_string())?;
    Ok((a, b, c))
}

fn coord0_gamma_m(m: i128) -> i128 {
    if m <= 2 {
        0
    } else {
        m * (m + 1) - 6
    }
}

fn check_zero_float_rust_sources(src_dir: &Path) -> Result<usize, String> {
    let mut count = 0usize;
    let forbidden_a = ["f", "32"].concat();
    let forbidden_b = ["f", "64"].concat();
    for entry in fs::read_dir(src_dir).map_err(|e| e.to_string())? {
        let entry = entry.map_err(|e| e.to_string())?;
        let p = entry.path();
        if p.extension().and_then(|x| x.to_str()) != Some("rs") {
            continue;
        }
        let content = fs::read_to_string(&p).map_err(|e| e.to_string())?;
        for (line_idx, line) in content.lines().enumerate() {
            let code = line.split("//").next().unwrap_or("");
            for tok in code.split(|c: char| !c.is_alphanumeric() && c != '_') {
                if tok == forbidden_a || tok == forbidden_b {
                    return Err(format!(
                        "forbidden floating-point token {:?} in {}:{}",
                        tok,
                        p.display(),
                        line_idx + 1
                    ));
                }
            }
        }
        count += 1;
    }
    Ok(count)
}

fn verify_nuclide_invariants(
    z: i128,
    mass_a: i128,
    n_33: i128,
    n_34: i128,
    n_12: i128,
    row: &BTreeMap<String, String>,
    full_check: bool,
) -> Result<(), String> {
    let pi_12 = 4i128;
    let rd_12 = 9i128;
    let pi_33 = 30i128;
    let rd_33 = 61i128;
    let pi_34 = 68i128;
    let rd_34 = 137i128;
    let c6_drop = 6i128;
    let base_34_contrast = Rat::new(rd_34, rd_34 - rd_12)?.sub(Rat::new(rd_34, rd_34 + rd_12)?)?;
    let three_quarters = Rat::new(3, 4)?;

    if z != n_33 || mass_a != n_33 + n_34 || n_12 != z {
        return Err(format!("carrier neutrality/mass mismatch on Z={} A={}", z, mass_a));
    }

    let inv_expected = format!("({},{},{})", n_33, n_34, n_12);
    if req_str(row, "inventory_tuple")? != inv_expected {
        return Err(format!("inventory_tuple mismatch on Z={}", z));
    }

    let u33 = n_33 % 2;
    let u34 = n_34 % 2;
    let u12 = n_12 % 2;
    let parity_expected = format!("({},{},{})", u33, u34, u12);
    if req_str(row, "parity_3tuple")? != parity_expected {
        return Err(format!("parity_3tuple mismatch on Z={}", z));
    }
    let n34_label = if u34 == 0 {
        format!("Even ({})", n_34)
    } else {
        format!("Odd ({})", n_34)
    };
    if req_str(row, "n34_parity")? != n34_label {
        return Err(format!("n34_parity mismatch on Z={}", z));
    }

    let mut m = 3i128;
    while coord0_gamma_m(m) < z {
        m += 1;
    }
    let inner_filled = coord0_gamma_m(m - 1);
    let outer_l = 2 * m;
    let outer_s = z - inner_filled;
    let open_gates = outer_l - outer_s;
    let adm_dwell = if open_gates >= 1 { 1i128 } else { 0i128 };

    if req_str(row, "coord0_ring")? != format!("C_{}", outer_l) {
        return Err(format!("coord0_ring mismatch on Z={}", z));
    }
    if req_str(row, "outer_seat_frac")? != format!("{}/{}", outer_s, outer_l) {
        return Err(format!("outer_seat_frac mismatch on Z={}", z));
    }

    let rho_outer_12 = if rd_12 < outer_l { rd_12 } else { outer_l };
    let p_gate_12 = 3 * rho_outer_12;
    let kappa_ring = Rat::new(outer_l, outer_l + rd_12)?;
    let rho_gate = Rat::new(outer_s, outer_l)?;

    let (t0, tx, screening, co_beat, reos_lambda, delta_close, x_shed) = if inner_filled == 0 {
        let t0 = Rat::from_int(n_12 * p_gate_12);
        let s_minus_1 = if outer_s > 1 { outer_s - 1 } else { 0 };
        let cx = kappa_ring.mul(Rat::from_int(s_minus_1 * p_gate_12))?.neg();
        let tx = t0.add(cx)?;
        let scr = tx.div(t0)?;
        let cb = tx.div(tx.add(Rat::from_int(p_gate_12))?)?;
        let reos = Rat::new(open_gates, outer_l)?;
        let ex = if n_34 > n_33 { n_34 - n_33 } else { 0 };
        let p_load = c6_drop * ex + (1 - adm_dwell) * 18;
        let d_cl = p_load - 18;
        let x_sh = if d_cl > 0 { d_cl } else { 0 };
        (t0, tx, scr, cb, reos, d_cl, x_sh)
    } else {
        let t0 = Rat::from_int(n_33 * p_gate_12);
        let cx = Rat::from_int(inner_filled * p_gate_12)
            .add(kappa_ring.mul(Rat::from_int((outer_s - 1) * p_gate_12))?)?
            .neg();
        let tx = t0.add(cx)?;
        let scr = tx.div(t0)?;
        let cb = tx.div(tx.add(Rat::from_int(p_gate_12))?)?;
        let prev_l = 2 * (m - 1);
        let reos = Rat::from_int(1)
            .sub(rho_gate)?
            .div(Rat::from_int(outer_l - prev_l))?;
        let p_load = c6_drop * (n_34 - n_33) + (1 - adm_dwell) * (p_gate_12 * outer_l);
        let c_cl = c6_drop * inner_filled;
        let d_cl = p_load - c_cl;
        let x_sh = if d_cl > 0 { d_cl } else { 0 };
        (t0, tx, scr, cb, reos, d_cl, x_sh)
    };

    let hyp_contrast = if u34 == 1 {
        screening.mul(base_34_contrast)?
    } else {
        Rat::from_int(0)
    };
    if req_str(row, "hyperfine_34_contrast")? != hyp_contrast.render() {
        return Err(format!("hyperfine_34_contrast mismatch on Z={}", z));
    }
    if req_i128(row, "delta_close_frg")? != delta_close {
        return Err(format!("delta_close_frg mismatch on Z={}", z));
    }
    if req_i128(row, "x_shedding_frg")? != x_shed {
        return Err(format!("x_shedding_frg mismatch on Z={}", z));
    }

    if full_check {
        let pi_core = n_33 * pi_33 + n_34 * pi_34;
        let pi_bound = n_12 * pi_12;
        let pi_tot = pi_core + pi_bound;
        let rd_sum = n_33 * rd_33 + n_34 * rd_34 + n_12 * rd_12;
        if req_i128(row, "pi_core")? != pi_core
            || req_i128(row, "pi_bound")? != pi_bound
            || req_i128(row, "pi_total")? != pi_tot
            || req_i128(row, "rd_unfolded_sum")? != rd_sum
        {
            return Err(format!("support/RD sum mismatch on Z={}", z));
        }
        let decl_exp = format!("0|-::{}:{}:0:{}<{}:0:{}::{}>", z, mass_a, outer_l, outer_s, outer_s, outer_l);
        if req_str(row, "coord0_seat_decl")? != decl_exp {
            return Err(format!("coord0_seat_decl mismatch on Z={}", z));
        }
        let t0x_exp = format!("{}->{}", t0.render_int_or_rat(), tx.render_int_or_rat());
        let val_s12 = three_quarters.mul(co_beat)?;
        if req_str(row, "T_val_0_to_x")? != t0x_exp
            || req_str(row, "frg_screening")? != screening.render()
            || req_str(row, "frg_co_beat")? != co_beat.render()
            || req_str(row, "valence_S1_S2")? != val_s12.render()
            || req_str(row, "reos_lambda")? != reos_lambda.render()
        {
            return Err(format!("FRG/REOS rational mismatch on Z={}", z));
        }
    }
    Ok(())
}

fn run_verifier(root: &Path, check_zero_float: bool) -> Result<String, String> {
    let checked_rs = if check_zero_float {
        check_zero_float_rust_sources(&root.join("crates/aod-matter1/src"))?
    } else {
        0
    };

    let m1_dir = root.join("manual2/data/m1");

    // 1. Primitives support table
    let prim_rows = read_csv_maps(&m1_dir.join("primitives_support_table.csv"))?;
    if prim_rows.len() != 5 {
        return Err("expected 5 primitive clauses".to_string());
    }
    for r in &prim_rows {
        let p = req_i128(r, "p_order")?;
        let q = req_i128(r, "q_base")?;
        let qp = q.pow(p as u32);
        let pi_v = qp + q;
        let rd_v = 2 * pi_v + 1;
        if req_i128(r, "q_pow_p")? != qp
            || req_i128(r, "pi_support")? != pi_v
            || req_i128(r, "rd_single_hinge")? != rd_v
        {
            return Err(format!("primitive polynomial mismatch on {}", req_str(r, "clause")?));
        }
    }

    // 2. Shell tier architecture
    let tier_rows = read_csv_maps(&m1_dir.join("shell_tier_architecture.csv"))?;
    if tier_rows.len() != 7 {
        return Err("expected 7 shell tiers K..Q".to_string());
    }
    let mut active_sum = 0i128;
    for r in &tier_rows {
        let n_idx = req_i128(r, "n_index")?;
        let mut odd_sum = 0i128;
        for ell in 0..n_idx {
            odd_sum += 2 * (2 * ell + 1);
        }
        if odd_sum != 2 * n_idx * n_idx || req_i128(r, "native_2n2")? != odd_sum {
            return Err(format!("2n^2 mismatch on tier n={}", n_idx));
        }
        active_sum += req_i128(r, "active_cap_int")?;
        if req_i128(r, "cumulative_active_z")? != active_sum {
            return Err(format!("cumulative_active_z mismatch on tier n={}", n_idx));
        }
    }
    if active_sum != 118 {
        return Err(format!("active K..Q sum {} != 118", active_sum));
    }

    // 3. Coord-0 enclosure ladder
    let coord_rows = read_csv_maps(&m1_dir.join("coord0_enclosure_ladder.csv"))?;
    if coord_rows.len() != 9 {
        return Err("expected 9 Coord-0 groups m=3..11".to_string());
    }
    for (idx, r) in coord_rows.iter().enumerate() {
        let m = (idx as i128) + 3;
        if req_i128(r, "group_m")? != m
            || req_i128(r, "enclosure_L")? != 2 * m
            || req_i128(r, "gamma_m")? != coord0_gamma_m(m)
        {
            return Err(format!("Coord-0 mismatch at m={}", m));
        }
    }

    // 4. All 118 primary element rows
    let elem_rows = read_csv_maps(&m1_dir.join("elements_1_118_primary_ledger.csv"))?;
    if elem_rows.len() != 118 {
        return Err(format!("expected 118 element rows, got {}", elem_rows.len()));
    }
    for (idx, r) in elem_rows.iter().enumerate() {
        let z = req_i128(r, "z")?;
        if z != (idx as i128) + 1 {
            return Err(format!("out-of-sequence Z={} at row {}", z, idx + 1));
        }
        let mass_a = req_i128(r, "mass_a")?;
        let n_33 = req_i128(r, "n_33")?;
        let n_34 = req_i128(r, "n_34")?;
        let n_12 = req_i128(r, "n_12")?;
        verify_nuclide_invariants(z, mass_a, n_33, n_34, n_12, r, true)?;
    }

    // 5. Companion & target nuclides
    let comp_rows = read_csv_maps(&m1_dir.join("companion_and_target_isotopes.csv"))?;
    for r in &comp_rows {
        let z = req_i128(r, "z")?;
        let mass_a = req_i128(r, "mass_a")?;
        let (n33, n34, n12) = parse_tuple3(req_str(r, "inventory_tuple")?)?;
        verify_nuclide_invariants(z, mass_a, n33, n34, n12, r, false)?;
    }

    // 6. Reaction balances
    let rxn_rows = read_csv_maps(&m1_dir.join("nuclear_reaction_balances.csv"))?;
    for r in &rxn_rows {
        let (l33, l34, l12) = parse_tuple3(req_str(r, "lhs_tuple")?)?;
        let (r33, r34, r12) = parse_tuple3(req_str(r, "rhs_tuple")?)?;
        let k_beta = req_i128(r, "beta_minus_steps")?;
        if (l33 + k_beta, l34 - k_beta, l12 + k_beta) != (r33, r34, r12) {
            return Err(format!("reaction balance failure on {}", req_str(r, "reaction_id")?));
        }
        if l33 + l34 != r33 + r34 || l33 - l12 != r33 - r12 {
            return Err(format!("baryon/charge failure on {}", req_str(r, "reaction_id")?));
        }
        let open_pi = req_i128(r, "open_duon_pi")?;
        let pi_l = 30 * l33 + 68 * l34 + 4 * l12;
        let pi_r = 30 * r33 + 68 * r34 + 4 * r12;
        if pi_l - pi_r != open_pi || open_pi != 34 * k_beta {
            return Err(format!("open_duon_pi failure on {}", req_str(r, "reaction_id")?));
        }
    }

    let json = format!(
        "{{\n  \"schema\": \"aod.manual2.s4.rust.report.v1\",\n  \"zero_float_rs_files\": {},\n  \"primary_elements_verified\": {},\n  \"companions_verified\": {},\n  \"reactions_verified\": {},\n  \"active_shell_sum\": {},\n  \"status\": \"PASS\"\n}}\n",
        checked_rs,
        elem_rows.len(),
        comp_rows.len(),
        rxn_rows.len(),
        active_sum
    );
    Ok(json)
}

fn main() {
    let args: Vec<String> = env::args().collect();
    let mut root = PathBuf::from(".");
    let mut check_zf = false;
    let mut report_out: Option<PathBuf> = None;

    let mut i = 1usize;
    while i < args.len() {
        match args[i].as_str() {
            "--root" => {
                i += 1;
                root = PathBuf::from(&args[i]);
            }
            "--check-zero-float" => {
                check_zf = true;
            }
            "--report" => {
                i += 1;
                report_out = Some(PathBuf::from(&args[i]));
            }
            other => {
                eprintln!("unknown argument: {}", other);
                std::process::exit(2);
            }
        }
        i += 1;
    }

    match run_verifier(&root, check_zf) {
        Ok(json) => {
            if let Some(rp) = report_out {
                if let Some(parent) = rp.parent() {
                    let _ = fs::create_dir_all(parent);
                }
                if let Err(e) = fs::write(&rp, &json) {
                    eprintln!("failed writing report {}: {}", rp.display(), e);
                    std::process::exit(1);
                }
            }
            print!("{}", json);
        }
        Err(e) => {
            eprintln!("S4 verification failed: {}", e);
            std::process::exit(1);
        }
    }
}
