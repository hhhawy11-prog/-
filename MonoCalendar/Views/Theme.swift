import SwiftUI
import UIKit

/// A deliberately tiny monochrome palette.  Every colour has a light and a dark
/// variant; nothing adds hue, which keeps the calendar strictly black and white.
enum Theme {
    static let background = adaptive(light: 0xFFFFFF, dark: 0x050505)
    static let surface = adaptive(light: 0xF4F4F1, dark: 0x141414)
    static let primary = adaptive(light: 0x0B0B0B, dark: 0xF5F5F2)
    static let secondary = adaptive(light: 0x6F6F6B, dark: 0x9A9A95)
    static let tertiary = adaptive(light: 0xA8A8A2, dark: 0x63635F)
    static let hairline = adaptive(light: 0xE6E6E1, dark: 0x252525)
    static let onHighlight = adaptive(light: 0xFFFFFF, dark: 0x000000)

    private static func adaptive(light: UInt32, dark: UInt32) -> Color {
        Color(uiColor: UIColor { traits in
            UIColor(hex: traits.userInterfaceStyle == .dark ? dark : light)
        })
    }
}

private extension UIColor {
    convenience init(hex: UInt32) {
        let red = CGFloat((hex >> 16) & 0xFF) / 255
        let green = CGFloat((hex >> 8) & 0xFF) / 255
        let blue = CGFloat(hex & 0xFF) / 255
        self.init(red: red, green: green, blue: blue, alpha: 1)
    }
}
