#![forbid(unsafe_code)]

use std::collections::BTreeMap;

use crate::json::JsonValue;

pub mod json {
    use std::collections::BTreeMap;

    #[derive(Debug, Clone, PartialEq)]
    pub enum JsonValue {
        Null,
        Bool(bool),
        Int(i64),
        Float(f64),
        Str(String),
        Array(Vec<JsonValue>),
        Object(BTreeMap<String, JsonValue>),
    }

    impl JsonValue {
        pub fn as_str(&self) -> Option<&str> {
            match self {
                JsonValue::Str(s) => Some(s.as_str()),
                _ => None,
            }
        }

        pub fn as_f64(&self) -> Option<f64> {
            match self {
                JsonValue::Float(f) => Some(*f),
                JsonValue::Int(i) => Some(*i as f64),
                _ => None,
            }
        }

        pub fn as_i64(&self) -> Option<i64> {
            match self {
                JsonValue::Int(i) => Some(*i),
                JsonValue::Float(f) if f.is_finite() && f.fract() == 0.0 => Some(*f as i64),
                _ => None,
            }
        }

        pub fn as_object(&self) -> Option<&BTreeMap<String, JsonValue>> {
            match self {
                JsonValue::Object(m) => Some(m),
                _ => None,
            }
        }

        pub fn to_json_string(&self) -> String {
            let mut out = String::new();
            self.write_json(&mut out);
            out
        }

        fn write_json(&self, out: &mut String) {
            match self {
                JsonValue::Null => out.push_str("null"),
                JsonValue::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
                JsonValue::Int(i) => out.push_str(&format!("{i}")),
                JsonValue::Float(n) => {
                    if !n.is_finite() {
                        out.push_str("null");
                    } else if *n == 0.0 {
                        out.push_str("0.0");
                    } else {
                        let s = format!("{n}");
                        out.push_str(&s);
                        if !s.contains('.') && !s.contains('e') && !s.contains('E') {
                            out.push_str(".0");
                        }
                    }
                }
                JsonValue::Str(s) => write_escaped_str(s, out),
                JsonValue::Array(arr) => {
                    out.push('[');
                    for (i, item) in arr.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        item.write_json(out);
                    }
                    out.push(']');
                }
                JsonValue::Object(map) => {
                    out.push('{');
                    for (i, (k, v)) in map.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        write_escaped_str(k, out);
                        out.push(':');
                        v.write_json(out);
                    }
                    out.push('}');
                }
            }
        }
    }

    fn write_escaped_str(s: &str, out: &mut String) {
        out.push('"');
        for ch in s.chars() {
            match ch {
                '"' => out.push_str("\\\""),
                '\\' => out.push_str("\\\\"),
                '\n' => out.push_str("\\n"),
                '\r' => out.push_str("\\r"),
                '\t' => out.push_str("\\t"),
                c if (c as u32) < 0x20 => out.push_str(&format!("\\u{:04x}", c as u32)),
                c => out.push(c),
            }
        }
        out.push('"');
    }

    struct Parser<'a> {
        bytes: &'a [u8],
        pos: usize,
    }

    impl<'a> Parser<'a> {
        fn new(s: &'a str) -> Self {
            Self {
                bytes: s.as_bytes(),
                pos: 0,
            }
        }

        fn skip_ws(&mut self) {
            while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_whitespace() {
                self.pos += 1;
            }
        }

        fn peek(&self) -> Option<u8> {
            self.bytes.get(self.pos).copied()
        }

        fn next(&mut self) -> Option<u8> {
            let b = self.peek()?;
            self.pos += 1;
            Some(b)
        }

        fn parse_value(&mut self) -> Result<JsonValue, String> {
            self.skip_ws();
            match self.peek() {
                Some(b'"') => self.parse_string().map(JsonValue::Str),
                Some(b'{') => self.parse_object(),
                Some(b'[') => self.parse_array(),
                Some(b't') => self.parse_literal(b"true", JsonValue::Bool(true)),
                Some(b'f') => self.parse_literal(b"false", JsonValue::Bool(false)),
                Some(b'n') => self.parse_literal(b"null", JsonValue::Null),
                Some(b'-') | Some(b'0'..=b'9') => self.parse_number(),
                Some(c) => Err(format!("Unexpected character '{}' at {}", c as char, self.pos)),
                None => Err("Unexpected end of JSON".to_string()),
            }
        }

        fn parse_literal(&mut self, lit: &[u8], val: JsonValue) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(lit) {
                self.pos += lit.len();
                Ok(val)
            } else {
                Err(format!("Invalid literal at {}", self.pos))
            }
        }

        fn parse_string(&mut self) -> Result<String, String> {
            if self.next() != Some(b'"') {
                return Err("Expected '\"'".to_string());
            }
            let mut out = String::new();
            while let Some(b) = self.next() {
                match b {
                    b'"' => return Ok(out),
                    b'\\' => match self.next() {
                        Some(b'"') => out.push('"'),
                        Some(b'\\') => out.push('\\'),
                        Some(b'/') => out.push('/'),
                        Some(b'b') => out.push('\u{0008}'),
                        Some(b'f') => out.push('\u{000c}'),
                        Some(b'n') => out.push('\n'),
                        Some(b'r') => out.push('\r'),
                        Some(b't') => out.push('\t'),
                        Some(b'u') => {
                            let hex = self.read_hex4()?;
                            if (0xD800..=0xDBFF).contains(&hex) {
                                if self.next() != Some(b'\\') || self.next() != Some(b'u') {
                                    return Err("Invalid UTF-16 surrogate pair".to_string());
                                }
                                let low = self.read_hex4()?;
                                let code = 0x10000
                                    + (((hex as u32 - 0xD800) << 10) | (low as u32 - 0xDC00));
                                let ch = char::from_u32(code).ok_or("Invalid codepoint")?;
                                out.push(ch);
                            } else {
                                let ch = char::from_u32(hex as u32).ok_or("Invalid codepoint")?;
                                out.push(ch);
                            }
                        }
                        _ => return Err("Invalid escape sequence".to_string()),
                    },
                    c if c < 0x80 => out.push(c as char),
                    _ => {
                        self.pos -= 1;
                        let rest = std::str::from_utf8(&self.bytes[self.pos..])
                            .map_err(|_| "Invalid UTF-8".to_string())?;
                        let ch = rest.chars().next().ok_or("EOF in string")?;
                        self.pos += ch.len_utf8();
                        out.push(ch);
                    }
                }
            }
            Err("Unterminated string".to_string())
        }

        fn read_hex4(&mut self) -> Result<u16, String> {
            let mut val: u16 = 0;
            for _ in 0..4 {
                let b = self.next().ok_or("Unexpected EOF in \\uXXXX")?;
                let d = match b {
                    b'0'..=b'9' => (b - b'0') as u16,
                    b'a'..=b'f' => (b - b'a' + 10) as u16,
                    b'A'..=b'F' => (b - b'A' + 10) as u16,
                    _ => return Err("Invalid hex digit".to_string()),
                };
                val = (val << 4) | d;
            }
            Ok(val)
        }

        fn parse_number(&mut self) -> Result<JsonValue, String> {
            let start = self.pos;
            if self.peek() == Some(b'-') {
                self.pos += 1;
            }
            let mut is_float = false;
            while matches!(self.peek(), Some(b'0'..=b'9')) {
                self.pos += 1;
            }
            if self.peek() == Some(b'.') {
                is_float = true;
                self.pos += 1;
                while matches!(self.peek(), Some(b'0'..=b'9')) {
                    self.pos += 1;
                }
            }
            if matches!(self.peek(), Some(b'e') | Some(b'E')) {
                is_float = true;
                self.pos += 1;
                if matches!(self.peek(), Some(b'+') | Some(b'-')) {
                    self.pos += 1;
                }
                while matches!(self.peek(), Some(b'0'..=b'9')) {
                    self.pos += 1;
                }
            }
            let s = std::str::from_utf8(&self.bytes[start..self.pos])
                .map_err(|_| "Invalid number".to_string())?;
            if is_float {
                let f: f64 = s.parse().map_err(|_| format!("Invalid float: {s}"))?;
                Ok(JsonValue::Float(f))
            } else {
                let i: i64 = s.parse().map_err(|_| format!("Invalid int: {s}"))?;
                Ok(JsonValue::Int(i))
            }
        }

        fn parse_array(&mut self) -> Result<JsonValue, String> {
            self.next();
            let mut arr = Vec::new();
            self.skip_ws();
            if self.peek() == Some(b']') {
                self.next();
                return Ok(JsonValue::Array(arr));
            }
            loop {
                arr.push(self.parse_value()?);
                self.skip_ws();
                match self.next() {
                    Some(b',') => continue,
                    Some(b']') => return Ok(JsonValue::Array(arr)),
                    _ => return Err("Expected ',' or ']' in array".to_string()),
                }
            }
        }

        fn parse_object(&mut self) -> Result<JsonValue, String> {
            self.next();
            let mut map = BTreeMap::new();
            self.skip_ws();
            if self.peek() == Some(b'}') {
                self.next();
                return Ok(JsonValue::Object(map));
            }
            loop {
                self.skip_ws();
                let key = self.parse_string()?;
                self.skip_ws();
                if self.next() != Some(b':') {
                    return Err("Expected ':' in object".to_string());
                }
                let val = self.parse_value()?;
                map.insert(key, val);
                self.skip_ws();
                match self.next() {
                    Some(b',') => continue,
                    Some(b'}') => return Ok(JsonValue::Object(map)),
                    _ => return Err("Expected ',' or '}' in object".to_string()),
                }
            }
        }
    }

    pub fn parse_json(s: &str) -> Result<JsonValue, String> {
        let mut p = Parser::new(s);
        let val = p.parse_value()?;
        p.skip_ws();
        if p.pos != p.bytes.len() {
            return Err("Trailing data after JSON value".to_string());
        }
        Ok(val)
    }
}

struct SplitMix64 {
    state: u64,
}

impl SplitMix64 {
    fn new(seed: u64) -> Self {
        Self { state: seed }
    }

    fn next_u64(&mut self) -> u64 {
        self.state = self.state.wrapping_add(0x9E37_79B9_7F4A_7C15);
        let mut z = self.state;
        z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
        z ^ (z >> 31)
    }

    fn next_f64(&mut self) -> f64 {
        let bits = self.next_u64() >> 11;
        (bits as f64) / 9007199254740992.0
    }
}

fn round4(v: f64) -> f64 {
    if v >= 0.0 {
        (v * 10000.0 + 0.5).floor() / 10000.0
    } else {
        -(((-v) * 10000.0 + 0.5).floor() / 10000.0)
    }
}

pub fn simulate_fatail_runway(
    cash_reserve: f64,
    monthly_burn: f64,
    months: i64,
    simulations: i64,
    pareto_alpha: f64,
    shock_scale: f64,
    barbell_safe_ratio: f64,
    seed: u64,
) -> JsonValue {
    let safe_cash = cash_reserve.max(0.0);
    let safe_burn = monthly_burn.max(0.0);
    let n_months = months.clamp(1, 120) as usize;
    let n_sims = simulations.clamp(1, 10000) as usize;
    let alpha = pareto_alpha.clamp(0.5, 10.0);
    let scale = shock_scale.clamp(0.0, 5.0);
    let barbell = barbell_safe_ratio.clamp(0.0, 1.0);

    let mut rng = SplitMix64::new(seed);
    let mut outcomes: Vec<f64> = Vec::with_capacity(n_sims);
    let mut survived = 0usize;

    for _ in 0..n_sims {
        let mut cash = safe_cash;
        for _ in 0..n_months {
            let u = rng.next_f64().max(1e-12);
            let pareto = (u.powf(-1.0 / alpha) - 1.0).min(20.0);
            let shock = scale * safe_burn * pareto * (1.0 - barbell * 0.6);
            cash -= safe_burn + shock;
        }
        if cash > 0.0 {
            survived += 1;
        }
        outcomes.push(cash);
    }

    outcomes.sort_by(|a, b| a.total_cmp(b));
    let survival_probability = round4((survived as f64) / (n_sims as f64));
    let p05_idx = ((n_sims as f64) * 0.05).floor() as usize;
    let var_95_cash = round4(outcomes[p05_idx.min(n_sims - 1)]);
    let loss_var_95 = round4((safe_cash - var_95_cash).max(0.0));
    let tail_k = ((n_sims as f64) * 0.01).floor().max(1.0) as usize;
    let cvar_99_cash = round4(outcomes[..tail_k.min(n_sims)].iter().sum::<f64>() / (tail_k.min(n_sims) as f64));
    let median_cash = round4(outcomes[n_sims / 2]);
    let barbell_resilience_score = round4((survival_probability * (0.5 + 0.5 * barbell)).min(1.0));
    let status = if survival_probability >= 0.85 {
        "resilient"
    } else if survival_probability >= 0.50 {
        "fragile"
    } else {
        "ruin_risk"
    };

    let mut out = BTreeMap::new();
    out.insert("simulations".to_string(), JsonValue::Int(n_sims as i64));
    out.insert("months".to_string(), JsonValue::Int(n_months as i64));
    out.insert("survival_probability".to_string(), JsonValue::Float(survival_probability));
    out.insert("median_final_cash".to_string(), JsonValue::Float(median_cash));
    out.insert("var_95_cash".to_string(), JsonValue::Float(var_95_cash));
    out.insert("loss_var_95".to_string(), JsonValue::Float(loss_var_95));
    out.insert("cvar_99_cash".to_string(), JsonValue::Float(cvar_99_cash));
    out.insert(
        "barbell_resilience_score".to_string(),
        JsonValue::Float(barbell_resilience_score),
    );
    out.insert("status".to_string(), JsonValue::Str(status.to_string()));
    JsonValue::Object(out)
}

pub fn compute_roche_org_limit(
    headcount: i64,
    management_layers: i64,
    avg_span_of_control: f64,
    coupling_density: f64,
) -> JsonValue {
    let n = headcount.max(1);
    let layers = management_layers.clamp(1, 12);
    let span = avg_span_of_control.clamp(2.0, 25.0);
    let coupling = coupling_density.clamp(0.05, 1.0);

    let comm_channels = ((n * (n - 1)) / 2) as f64 * coupling;
    let tidal_stress = round4((layers as f64) * ((n as f64) / span) * coupling);
    let raw_limit = (span * (2.4 / coupling) / (0.5 * (layers as f64)).max(1.0) + 0.5).floor() as i64;
    let roche_limit = raw_limit.max(5);
    let tidal_ratio = round4((n as f64) / (roche_limit as f64));
    let velocity_retention = round4((1.0 / (1.0 + tidal_ratio * tidal_ratio * 0.65)).max(0.05));
    let status = if tidal_ratio <= 0.75 {
        "coherent"
    } else if tidal_ratio <= 1.0 {
        "tidal_strain"
    } else {
        "roche_disruption"
    };

    let mut out = BTreeMap::new();
    out.insert("headcount".to_string(), JsonValue::Int(n));
    out.insert("management_layers".to_string(), JsonValue::Int(layers));
    out.insert("roche_headcount_limit".to_string(), JsonValue::Int(roche_limit));
    out.insert("effective_comm_channels".to_string(), JsonValue::Float(round4(comm_channels)));
    out.insert("bureaucratic_tidal_stress".to_string(), JsonValue::Float(tidal_stress));
    out.insert("tidal_ratio".to_string(), JsonValue::Float(tidal_ratio));
    out.insert("velocity_retention".to_string(), JsonValue::Float(velocity_retention));
    out.insert("status".to_string(), JsonValue::Str(status.to_string()));
    JsonValue::Object(out)
}

pub fn ok_response(result: JsonValue) -> JsonValue {
    let mut m = BTreeMap::new();
    m.insert("ok".to_string(), JsonValue::Bool(true));
    m.insert("result".to_string(), result);
    JsonValue::Object(m)
}

pub fn err_response(msg: &str) -> JsonValue {
    let mut m = BTreeMap::new();
    m.insert("ok".to_string(), JsonValue::Bool(false));
    m.insert("error".to_string(), JsonValue::Str(msg.to_string()));
    JsonValue::Object(m)
}

pub fn dispatch_request(req: &JsonValue) -> JsonValue {
    let Some(map) = req.as_object() else {
        return err_response("Request must be a JSON object");
    };
    let op = map.get("op").and_then(|v| v.as_str()).unwrap_or("");
    let payload = map.get("payload").and_then(|v| v.as_object());

    match op {
        "ping" => {
            let mut res = BTreeMap::new();
            res.insert("worker".to_string(), JsonValue::Str("fat-tail-worker".to_string()));
            res.insert("version".to_string(), JsonValue::Str(env!("CARGO_PKG_VERSION").to_string()));
            res.insert("forbid_unsafe".to_string(), JsonValue::Bool(true));
            ok_response(JsonValue::Object(res))
        }
        "simulate_fatail_runway" => {
            let cash = payload.and_then(|p| p.get("cash_reserve")).and_then(|v| v.as_f64()).unwrap_or(100_000.0);
            let burn = payload.and_then(|p| p.get("monthly_burn")).and_then(|v| v.as_f64()).unwrap_or(5_000.0);
            let months = payload.and_then(|p| p.get("months")).and_then(|v| v.as_i64()).unwrap_or(12);
            let sims = payload.and_then(|p| p.get("simulations")).and_then(|v| v.as_i64()).unwrap_or(500);
            let alpha = payload.and_then(|p| p.get("pareto_alpha")).and_then(|v| v.as_f64()).unwrap_or(1.5);
            let scale = payload.and_then(|p| p.get("shock_scale")).and_then(|v| v.as_f64()).unwrap_or(0.25);
            let barbell = payload.and_then(|p| p.get("barbell_safe_ratio")).and_then(|v| v.as_f64()).unwrap_or(0.85);
            let seed = payload.and_then(|p| p.get("seed")).and_then(|v| v.as_i64()).unwrap_or(42).max(0) as u64;
            ok_response(simulate_fatail_runway(cash, burn, months, sims, alpha, scale, barbell, seed))
        }
        "compute_roche_org_limit" => {
            let hc = payload.and_then(|p| p.get("headcount")).and_then(|v| v.as_i64()).unwrap_or(12);
            let layers = payload.and_then(|p| p.get("management_layers")).and_then(|v| v.as_i64()).unwrap_or(2);
            let span = payload.and_then(|p| p.get("avg_span_of_control")).and_then(|v| v.as_f64()).unwrap_or(6.0);
            let coupling = payload.and_then(|p| p.get("coupling_density")).and_then(|v| v.as_f64()).unwrap_or(0.35);
            ok_response(compute_roche_org_limit(hc, layers, span, coupling))
        }
        _ => err_response(&format!("Unknown op '{op}'")),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_fatail_runway_and_roche() {
        let sim = simulate_fatail_runway(120_000.0, 5_000.0, 12, 200, 1.5, 0.25, 0.85, 42);
        let obj = sim.as_object().unwrap();
        let sp = obj["survival_probability"].as_f64().unwrap();
        assert!((0.0..=1.0).contains(&sp));

        let roche = compute_roche_org_limit(80, 5, 5.0, 0.6);
        assert_eq!(roche.as_object().unwrap()["status"].as_str(), Some("roche_disruption"));
    }
}
