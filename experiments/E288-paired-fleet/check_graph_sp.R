# Called by test_graph_sp.py from the workspace root; no simulation or files.
.libPaths(c("tmp/rep-r/lib", .libPaths()))
library(multichangepoints)
cut <- as.numeric(commandArgs(trailingOnly = TRUE)[1])
x <- scan("stdin", quiet = TRUE)
stopifnot(length(x) == 72000L)
evidence <- matrix(x, nrow = 720)
W <- matrix(0, 100, 100)
i <- which((1:99) %% 20 != 0)
W[cbind(i, i + 1)] <- 1
g <- ProximityGraph(W + t(W))
for (criterion in c("ARL", "PFA")) {
  for (focus in c(0, 0.8)) {
    det <- LocalizedDetector(100, criterion = criterion,
      threshold = cut / if (criterion == "ARL") 100 else 72000,
      spending = rep(1 / 720, 720), proximity_graph = g,
      kernel = exponential_kernel(1.5), zeta = focus)
    result <- run_detector(det, evidence)
    times <- vapply(result$stream_results, function(s) min(721, s$stopping_time), 0)
    cat(times, "\n")
  }
}
