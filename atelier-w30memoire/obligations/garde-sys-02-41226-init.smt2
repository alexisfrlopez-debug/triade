; OBLIGATION garde-sys-02-41226-init — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base_init () Int)
(assert
 (= base_init 5242852))
(assert
 (let (($x56 (and (>= (+ base_init 28) 5242880) (<= (+ (+ base_init 28) 4096) 5246976))))
(not $x56)))
(check-sat)
