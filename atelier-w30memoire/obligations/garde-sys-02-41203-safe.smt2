; OBLIGATION garde-sys-02-41203-safe — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base () Int)
(declare-fun addr () Int)
(assert
 (and (>= (+ base 36) 5242880) (<= (+ (+ base 36) 4096) 5246976)))
(assert
 (let ((?x26 (+ base 36)))
 (= addr ?x26)))
(assert
 (let (($x83 (>= addr 5246976)))
(or (< addr 5242880) $x83)))
(check-sat)
