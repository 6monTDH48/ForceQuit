using System.Globalization;

namespace ForceQuit.Core
{
    public static class Money
    {
        static readonly NumberFormatInfo Numbers = new NumberFormatInfo
        {
            NumberDecimalSeparator = ",",
            NumberGroupSeparator = " ",
            NumberGroupSizes = new[] { 3 },
        };

        public static string Format(long cents)
        {
            return (cents / 100m).ToString("#,##0.00", Numbers) + " €";
        }

        public static string FormatSigned(long cents)
        {
            return (cents >= 0 ? "+" : "−") + Format(System.Math.Abs(cents));
        }

        public static string Number(long value)
        {
            return value.ToString("#,##0", Numbers);
        }
    }
}
