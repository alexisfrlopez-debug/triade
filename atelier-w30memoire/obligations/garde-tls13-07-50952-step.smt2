; OBLIGATION garde-tls13-07-50952-step — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base_t () Int)
(declare-fun base_t1 () Int)
(assert
 (and (>= (+ base_t 16) 5242880) (<= (+ (+ base_t 16) 4096) 5246976)))
(assert
 (= base_t1 base_t))
(assert
 (let (($x126 (and (>= (+ base_t1 16) 5242880) (<= (+ (+ base_t1 16) 4096) 5246976))))
(not $x126)))
(check-sat)
