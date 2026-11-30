; OBLIGATION garde-sys-02-41130-init — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base_init () Int)
(assert
 (= base_init 5242848))
(assert
 (let (($x91 (and (>= (+ base_init 32) 5242880) (<= (+ (+ base_init 32) 4096) 5246976))))
(not $x91)))
(check-sat)
