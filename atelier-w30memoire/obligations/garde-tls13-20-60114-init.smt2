; OBLIGATION garde-tls13-20-60114-init — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base_init () Int)
(assert
 (= base_init 5242877))
(assert
 (let (($x51 (and (>= (+ base_init 3) 5242880) (<= (+ (+ base_init 3) 4096) 5246976))))
(not $x51)))
(check-sat)
