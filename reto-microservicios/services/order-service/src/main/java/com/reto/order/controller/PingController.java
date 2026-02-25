package com.reto.order.controller;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/orders")
public class PingController {
    @GetMapping("/ping")
    public String ping() {
        return "order ok";
    }
}
