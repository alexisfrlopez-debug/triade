; OBLIGATION garde-tls13-04-49964-safe — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base () Int)
(declare-fun addr () Int)
(assert
 (and (>= (+ base 0) 5242880) (<= (+ (+ base 0) 4096) 5246976)))
(assert
 (let ((?x37 (+ base 0)))
 (= addr ?x37)))
(assert
 (let (($x83 (>= addr 5246976)))
(or (< addr 5242880) $x83)))
(check-sat)
