; OBLIGATION garde-tls13-07-50960-init — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base_init () Int)
(assert
 (= base_init 5242856))
(assert
 (let (($x26 (and (>= (+ base_init 24) 5242880) (<= (+ (+ base_init 24) 4096) 5246976))))
(not $x26)))
(check-sat)
