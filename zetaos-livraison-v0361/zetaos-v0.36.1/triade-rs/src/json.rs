//! Le JSON strict du format 2 et sa forme canonique (RFC 8785, JCS).
//!
//! Le format n'accepte qu'un sous-ensemble d'I-JSON : `null`, les booléens, les **entiers**
//! dans ±(2^53−1), les chaînes, les tableaux, les objets. Trois refus, nommés : les nombres
//! flottants (forme non stable entre implantations), les entiers au-delà de ±(2^53−1), les
//! substituts isolés (`\uD800`–`\uDFFF` sans paire). Les clés en double sont refusées aussi —
//! une forme canonique n'en a que faire.
//!
//! La forme canonique : clés triées par unités de code UTF-16 (l'astrale avant U+FFFF),
//! séparateurs compacts, chaînes selon `JSON.stringify` d'ECMAScript, UTF-8.
//!
//! -----
//!
//! Format 2's strict JSON and its canonical form (RFC 8785, JCS).
//!
//! The format accepts an I-JSON subset only: `null`, booleans, **integers** within
//! ±(2^53−1), strings, arrays, objects. Three refusals, named: floating-point numbers (a form
//! not stable across implementations), integers beyond ±(2^53−1), lone surrogates. Duplicate
//! keys are refused as well — a canonical form has no use for them.
//!
//! The canonical form: keys sorted by UTF-16 code units (the astral before U+FFFF), compact
//! separators, strings per ECMAScript's `JSON.stringify`, UTF-8.

use std::fmt;

/// Une valeur du format · a value of the format.
#[derive(Debug, Clone, PartialEq)]
pub enum Value {
    Null,
    Bool(bool),
    Int(i64),
    Str(String),
    Arr(Vec<Value>),
    Obj(Vec<(String, Value)>),
}

/// Les refus et les fautes de syntaxe · the refusals and syntax faults.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Error {
    /// Un nombre flottant · a floating-point number.
    Float,
    /// Un entier hors ±(2^53−1) · an integer beyond ±(2^53−1).
    IntOutOfRange,
    /// Un substitut isolé · a lone surrogate.
    LoneSurrogate,
    /// Une clé en double · a duplicate key.
    DuplicateKey(String),
    /// Faute de syntaxe à l'octet indiqué · a syntax fault at the given byte.
    Syntax(usize, String),
    /// Des données après la valeur · data after the value.
    Trailing(usize),
}

impl fmt::Display for Error {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Error::Float => write!(f, "floats are not allowed in a canonical payload (use ints or strings)"),
            Error::IntOutOfRange => write!(f, "integers beyond +/-(2^53-1) must travel as strings, not numbers"),
            Error::LoneSurrogate => write!(f, "strings must be valid Unicode (no unpaired surrogate)"),
            Error::DuplicateKey(k) => write!(f, "duplicate object key {:?}", k),
            Error::Syntax(at, why) => write!(f, "malformed JSON at byte {}: {}", at, why),
            Error::Trailing(at) => write!(f, "unexpected data after the JSON value at byte {}", at),
        }
    }
}

impl std::error::Error for Error {}

impl Value {
    /// La valeur d'une clé d'objet · an object's value for a key.
    pub fn get(&self, key: &str) -> Option<&Value> {
        match self {
            Value::Obj(pairs) => pairs.iter().find(|(k, _)| k == key).map(|(_, v)| v),
            _ => None,
        }
    }

    /// La valeur si c'est un objet · the object's pairs, if this is an object.
    pub fn as_obj(&self) -> Option<&[(String, Value)]> {
        match self {
            Value::Obj(pairs) => Some(pairs),
            _ => None,
        }
    }

    /// La valeur si c'est une chaîne · the string, if this is one.
    pub fn as_str(&self) -> Option<&str> {
        match self {
            Value::Str(s) => Some(s),
            _ => None,
        }
    }

    /// La valeur si c'est un entier · the integer, if this is one.
    pub fn as_int(&self) -> Option<i64> {
        match self {
            Value::Int(n) => Some(*n),
            _ => None,
        }
    }
}

const MAX_SAFE_INT: i64 = (1i64 << 53) - 1;

struct Parser<'a> {
    s: &'a str,
    i: usize,
}

impl<'a> Parser<'a> {
    fn ws(&mut self) {
        while let Some(&c) = self.s.as_bytes().get(self.i) {
            if c == b' ' || c == b'\t' || c == b'\n' || c == b'\r' {
                self.i += 1;
            } else {
                break;
            }
        }
    }

    fn err<T>(&self, why: &str) -> Result<T, Error> {
        Err(Error::Syntax(self.i, why.to_string()))
    }

    fn value(&mut self) -> Result<Value, Error> {
        self.ws();
        match self.s.as_bytes().get(self.i) {
            Some(b'n') => self.lit("null", Value::Null),
            Some(b't') => self.lit("true", Value::Bool(true)),
            Some(b'f') => self.lit("false", Value::Bool(false)),
            Some(b'"') => self.string().map(Value::Str),
            Some(b'[') => self.array(),
            Some(b'{') => self.object(),
            Some(c) if c.is_ascii_digit() || *c == b'-' => self.number(),
            Some(_) => self.err("unexpected character"),
            None => self.err("unexpected end of input"),
        }
    }

    fn lit(&mut self, word: &str, v: Value) -> Result<Value, Error> {
        if self.s[self.i..].starts_with(word) {
            self.i += word.len();
            Ok(v)
        } else {
            self.err("malformed literal")
        }
    }

    fn number(&mut self) -> Result<Value, Error> {
        let start = self.i;
        if self.s.as_bytes().get(self.i) == Some(&b'-') {
            self.i += 1;
        }
        match self.s.as_bytes().get(self.i) {
            Some(b'0') => self.i += 1,
            Some(c) if c.is_ascii_digit() => {
                while self.s.as_bytes().get(self.i).is_some_and(u8::is_ascii_digit) {
                    self.i += 1;
                }
            }
            _ => return self.err("malformed number"),
        }
        if matches!(self.s.as_bytes().get(self.i), Some(b'.') | Some(b'e') | Some(b'E')) {
            return Err(Error::Float);
        }
        match self.s[start..self.i].parse::<i64>() {
            Ok(n) if -MAX_SAFE_INT <= n && n <= MAX_SAFE_INT => Ok(Value::Int(n)),
            Ok(_) => Err(Error::IntOutOfRange),
            Err(_) => Err(Error::IntOutOfRange),
        }
    }

    fn hex4(&mut self) -> Result<u32, Error> {
        let at = self.i;
        let text = self.s.get(self.i..self.i + 4).ok_or_else(|| Error::Syntax(at, "truncated \\u escape".into()))?;
        let n = u32::from_str_radix(text, 16).map_err(|_| Error::Syntax(at, "malformed \\u escape".into()))?;
        self.i += 4;
        Ok(n)
    }

    fn string(&mut self) -> Result<String, Error> {
        self.i += 1; // l'ouvrant · the opening quote
        let mut out = String::new();
        loop {
            let at = self.i;
            let ch = self.s[at..].chars().next().ok_or_else(|| Error::Syntax(at, "unterminated string".into()))?;
            match ch {
                '"' => {
                    self.i += 1;
                    return Ok(out);
                }
                '\\' => {
                    self.i += 1;
                    let esc = self.s.as_bytes().get(self.i).ok_or_else(|| Error::Syntax(at, "unterminated escape".into()))?;
                    self.i += 1;
                    match esc {
                        b'"' => out.push('"'),
                        b'\\' => out.push('\\'),
                        b'/' => out.push('/'),
                        b'b' => out.push('\u{0008}'),
                        b'f' => out.push('\u{000C}'),
                        b'n' => out.push('\n'),
                        b'r' => out.push('\r'),
                        b't' => out.push('\t'),
                        b'u' => {
                            let n = self.hex4()?;
                            match n {
                                0xDC00..=0xDFFF => return Err(Error::LoneSurrogate),
                                0xD800..=0xDBFF => {
                                    // une paire : le substitut haut exige le bas · a pair: the high surrogate requires the low one
                                    if self.s.as_bytes().get(self.i) != Some(&b'\\') || self.s.as_bytes().get(self.i + 1) != Some(&b'u') {
                                        return Err(Error::LoneSurrogate);
                                    }
                                    self.i += 2;
                                    let lo = self.hex4()?;
                                    if !(0xDC00..=0xDFFF).contains(&lo) {
                                        return Err(Error::LoneSurrogate);
                                    }
                                    let c = 0x10000 + ((n - 0xD800) << 10) + (lo - 0xDC00);
                                    out.push(char::from_u32(c).ok_or(Error::LoneSurrogate)?);
                                }
                                _ => out.push(char::from_u32(n).ok_or_else(|| Error::Syntax(at, "invalid code point".into()))?),
                            }
                        }
                        _ => return Err(Error::Syntax(at, "unknown escape".into())),
                    }
                }
                c if (c as u32) < 0x20 => return Err(Error::Syntax(at, "unescaped control character".into())),
                c => {
                    out.push(c);
                    self.i += c.len_utf8();
                }
            }
        }
    }

    fn array(&mut self) -> Result<Value, Error> {
        self.i += 1;
        let mut items = Vec::new();
        self.ws();
        if self.s.as_bytes().get(self.i) == Some(&b']') {
            self.i += 1;
            return Ok(Value::Arr(items));
        }
        loop {
            items.push(self.value()?);
            self.ws();
            match self.s.as_bytes().get(self.i) {
                Some(b',') => self.i += 1,
                Some(b']') => {
                    self.i += 1;
                    return Ok(Value::Arr(items));
                }
                _ => return self.err("expected ',' or ']'"),
            }
        }
    }

    fn object(&mut self) -> Result<Value, Error> {
        self.i += 1;
        let mut pairs: Vec<(String, Value)> = Vec::new();
        self.ws();
        if self.s.as_bytes().get(self.i) == Some(&b'}') {
            self.i += 1;
            return Ok(Value::Obj(pairs));
        }
        loop {
            self.ws();
            if self.s.as_bytes().get(self.i) != Some(&b'"') {
                return self.err("expected a string key");
            }
            let key = self.string()?;
            self.ws();
            if self.s.as_bytes().get(self.i) != Some(&b':') {
                return self.err("expected ':'");
            }
            self.i += 1;
            let value = self.value()?;
            if pairs.iter().any(|(k, _)| *k == key) {
                return Err(Error::DuplicateKey(key));
            }
            pairs.push((key, value));
            self.ws();
            match self.s.as_bytes().get(self.i) {
                Some(b',') => self.i += 1,
                Some(b'}') => {
                    self.i += 1;
                    return Ok(Value::Obj(pairs));
                }
                _ => return self.err("expected ',' or '}'"),
            }
        }
    }
}

/// Analyse un document JSON strict ; des données après la valeur sont refusées.
/// Parses a strict JSON document; data after the value is refused.
pub fn parse_json(text: &str) -> Result<Value, Error> {
    let mut p = Parser { s: text, i: 0 };
    let v = p.value()?;
    p.ws();
    if p.i != p.s.len() {
        return Err(Error::Trailing(p.i));
    }
    Ok(v)
}

/// Une chaîne selon ECMAScript `JSON.stringify` (RFC 8785 §3.2.2.2).
/// A string per ECMAScript's `JSON.stringify` (RFC 8785 §3.2.2.2).
pub fn escape_string(s: &str, out: &mut String) {
    out.push('"');
    for c in s.chars() {
        match c {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\u{0008}' => out.push_str("\\b"),
            '\u{000C}' => out.push_str("\\f"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if (c as u32) < 0x20 => out.push_str(&format!("\\u{:04x}", c as u32)),
            c => out.push(c),
        }
    }
    out.push('"');
}

fn write_canonical(v: &Value, out: &mut String) {
    match v {
        Value::Null => out.push_str("null"),
        Value::Bool(true) => out.push_str("true"),
        Value::Bool(false) => out.push_str("false"),
        Value::Int(n) => out.push_str(&n.to_string()),
        Value::Str(s) => escape_string(s, out),
        Value::Arr(items) => {
            out.push('[');
            for (i, item) in items.iter().enumerate() {
                if i > 0 {
                    out.push(',');
                }
                write_canonical(item, out);
            }
            out.push(']');
        }
        Value::Obj(pairs) => {
            // tri des clés en unités de code UTF-16 · keys sorted by UTF-16 code units
            let mut keys: Vec<&(String, Value)> = pairs.iter().collect();
            keys.sort_by(|a, b| a.0.encode_utf16().cmp(b.0.encode_utf16()));
            out.push('{');
            for (i, (k, v)) in keys.iter().enumerate() {
                if i > 0 {
                    out.push(',');
                }
                escape_string(k, out);
                out.push(':');
                write_canonical(v, out);
            }
            out.push('}');
        }
    }
}

/// La forme canonique RFC 8785 d'une valeur · a value's RFC 8785 canonical form.
pub fn canonical_json(v: &Value) -> String {
    let mut out = String::new();
    write_canonical(v, &mut out);
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn utf16_order_puts_the_astral_before_uffff() {
        let v = parse_json(r#"{"a":3,"\uFFFF":1,"\uD834\uDD1E":2}"#).unwrap();
        assert_eq!(canonical_json(&v), "{\"a\":3,\"\u{1D11E}\":2,\"\u{FFFF}\":1}");
    }

    #[test]
    fn the_three_refusals_are_named() {
        assert_eq!(parse_json("[3.14]").unwrap_err(), Error::Float);
        assert_eq!(parse_json("[1e2]").unwrap_err(), Error::Float);
        assert_eq!(parse_json("[9007199254740992]").unwrap_err(), Error::IntOutOfRange);
        assert_eq!(parse_json(r#"["\uD800"]"#).unwrap_err(), Error::LoneSurrogate);
        assert_eq!(parse_json(r#"["\uDC00"]"#).unwrap_err(), Error::LoneSurrogate);
        assert_eq!(parse_json(r#"["\uD834A"]"#).unwrap_err(), Error::LoneSurrogate);
        assert_eq!(parse_json(r#"{"a":1,"a":2}"#).unwrap_err(), Error::DuplicateKey("a".into()));
    }

    #[test]
    fn strings_follow_ecmascript() {
        let v = parse_json(r#""€$\u000f\nA'B\"\\\"/""#).unwrap();
        assert_eq!(canonical_json(&v), "\"€$\\u000f\\nA'B\\\"\\\\\\\"/\"");
    }

    #[test]
    fn a_number_keeps_the_canonical_spelling() {
        // JSON n'admet ni zéro de tête ni signe sans chiffre : « 01 », « -00 », « -x » se refusent ; « 0 », « -7 », « 10 » passent
        // JSON admits neither a leading zero nor a sign without a digit: "01", "-00", "-x" are refused; "0", "-7", "10" pass
        for text in ["[0]", "[-0]", "[-7]", "[10]"] {
            assert!(parse_json(text).is_ok(), "{} must parse · doit se lire", text);
        }
        for text in ["[01]", "[-01]", "[00]", "[0x1]"] {
            assert!(parse_json(text).is_err(), "{} must be refused · doit se refuser", text);
        }
        assert_eq!(parse_json("[-x]").unwrap_err(), Error::Syntax(2, "malformed number".into()));
        assert_eq!(parse_json("[x]").unwrap_err(), Error::Syntax(1, "unexpected character".into()));
    }

    #[test]
    fn a_string_holds_no_raw_control_character() {
        // un caractère de contrôle brut (inférieur à U+0020) se refuse dans une chaîne ; échappé, il passe — la règle de JSON
        // a raw control character (below U+0020) is refused inside a string; escaped, it passes — JSON's rule
        for text in ["\"a\nb\"", "\"a\tb\"", "\"a\u{1}b\""] {
            assert!(matches!(parse_json(text), Err(Error::Syntax(_, ref why)) if why == "unescaped control character"), "{:?} must be refused · doit se refuser", text);
        }
        assert_eq!(parse_json(r#""a\nb""#).unwrap(), Value::Str("a\nb".into()));
        assert_eq!(parse_json(r#""a\u001Fb""#).unwrap(), Value::Str("a\u{1F}b".into()));
        assert_eq!(parse_json("\"\u{7F}\"").unwrap(), Value::Str("\u{7F}".into()));   // U+007F n'est pas un caractère de contrôle pour JSON · not a control character to JSON
    }

    #[test]
    fn every_simple_escape_is_read() {
        // les huit échappements simples de JSON se lisent ; tout autre se refuse · JSON's eight simple escapes are read; any other is refused
        let v = parse_json(r#""\/\b\f\n\r\t\"\\""#).unwrap();
        assert_eq!(v, Value::Str("/\u{0008}\u{000C}\n\r\t\"\\".into()));
        assert_eq!(canonical_json(&v), "\"/\\b\\f\\n\\r\\t\\\"\\\\\"");
        assert!(matches!(parse_json(r#""\x41""#), Err(Error::Syntax(_, ref why)) if why == "unknown escape"), "an unknown escape is refused · un échappement inconnu se refuse");
    }

    #[test]
    fn a_lone_high_surrogate_is_named_whatever_follows_it() {
        // un substitut haut exige un substitut bas écrit « \u » : sinon la faute se nomme, jamais ne devient une autre faute
        // a high surrogate requires a low one written "\u": otherwise the fault is named, never turned into another fault
        for text in [r#""\uD834A""#, r#""\uD834\x""#, "\"\\uD834\\\"\"", r#""\uD834""#] {
            assert_eq!(parse_json(text).unwrap_err(), Error::LoneSurrogate, "{:?} · a lone high surrogate · un substitut haut isolé", text);
        }
        assert_eq!(parse_json(r#""\uD834\uDD1E""#).unwrap(), Value::Str("\u{1D11E}".into()));
    }
}
