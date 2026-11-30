; OBLIGATION garde-tls13-20-60098-init — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base_init () Int)
(assert
 (= base_init 5242879))
(assert
 (let (($x93 (and (>= (+ base_init 1) 5242880) (<= (+ (+ base_init 1) 4096) 5246976))))
(not $x93)))
(check-sat)
