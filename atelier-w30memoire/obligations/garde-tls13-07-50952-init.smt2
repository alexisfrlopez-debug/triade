; OBLIGATION garde-tls13-07-50952-init — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base_init () Int)
(assert
 (= base_init 5242864))
(assert
 (let (($x114 (and (>= (+ base_init 16) 5242880) (<= (+ (+ base_init 16) 4096) 5246976))))
(not $x114)))
(check-sat)
