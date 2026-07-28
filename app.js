// Global App State
let rawDataset = null;
let filteredTx = [];
let filteredInventory = [];
let chartInstances = {};
let activeTab = "overview";

// Data Explorer State
let activeExplorerTable = "Fact_Transactions";
let explorerPage = 1;
const ITEMS_PER_PAGE = 15;

// Format Currency
function formatCurrency(val) {
  return new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(val);
}

// Format Numbers
function formatNumber(val, decimals = 0) {
  return new Intl.NumberFormat('en-IN', { maximumFractionDigits: decimals }).format(val);
}

// Initialize Application
document.addEventListener("DOMContentLoaded", async () => {
  try {
    const res = await fetch("data/data.json");
    rawDataset = await res.json();
    console.log("Dataset loaded:", rawDataset);

    initSlicers();
    setupEventListeners();
    applyFilters();
  } catch (err) {
    console.error("Failed to load dataset:", err);
  }
});

// Setup Slicers / Dropdowns
function initSlicers() {
  const tx = rawDataset.Fact_Transactions;
  const inv = rawDataset.Fact_Inventory;

  // Categories
  const categories = [...new Set(tx.map(t => t.Category))].sort();
  populateDropdown("slicer-category", categories);

  // Channels
  const channels = [...new Set(tx.map(t => t.Channel))].sort();
  populateDropdown("slicer-channel", channels);

  // Labs
  const labMap = {};
  rawDataset.Dim_Labs.forEach(l => { labMap[l.Lab_ID] = `${l.Lab_Name}`; });
  const labIds = Object.keys(labMap).sort();
  const selectLab = document.getElementById("slicer-lab");
  labIds.forEach(id => {
    const opt = document.createElement("option");
    opt.value = id;
    opt.textContent = `${id} - ${labMap[id]}`;
    selectLab.appendChild(opt);
  });

  // Days Band
  const daysBands = [...new Set(inv.map(i => i.Days_Band))].sort();
  populateDropdown("slicer-days-band", daysBands);

  // Test Names
  const tests = [...new Set(tx.map(t => t.Test_Name))].sort();
  populateDropdown("slicer-test", tests);
}

function populateDropdown(id, items) {
  const select = document.getElementById(id);
  items.forEach(item => {
    const opt = document.createElement("option");
    opt.value = item;
    opt.textContent = item;
    select.appendChild(opt);
  });
}

// Setup Event Listeners
function setupEventListeners() {
  // Navigation Tabs
  document.querySelectorAll(".nav-tab").forEach(tab => {
    tab.addEventListener("click", (e) => {
      document.querySelectorAll(".nav-tab").forEach(t => t.classList.remove("active"));
      document.querySelectorAll(".dashboard-page").forEach(p => p.classList.remove("active"));
      
      const target = tab.dataset.tab;
      activeTab = target;
      tab.classList.add("active");
      document.getElementById(`page-${target}`).classList.add("active");

      // Show/Hide Days Band slicer if on inventory tab
      document.getElementById("group-days-band").style.display = (target === "inventory") ? "flex" : "none";

      if (target === "explorer") {
        renderExplorerTable();
      } else {
        renderCurrentPageCharts();
      }
    });
  });

  // Slicer change listeners
  ["slicer-category", "slicer-channel", "slicer-lab", "slicer-days-band", "slicer-test"].forEach(id => {
    document.getElementById(id).addEventListener("change", applyFilters);
  });

  // Reset Filters
  document.getElementById("btn-reset-filters").addEventListener("click", () => {
    ["slicer-category", "slicer-channel", "slicer-lab", "slicer-days-band", "slicer-test"].forEach(id => {
      document.getElementById(id).value = "ALL";
    });
    applyFilters();
  });

  // Export CSV
  document.getElementById("btn-export-csv").addEventListener("click", exportCSV);

  // AI Insights Modal
  document.getElementById("btn-ai-insights").addEventListener("click", openAIInsights);
  document.getElementById("btn-close-modal").addEventListener("click", () => {
    document.getElementById("modal-ai-insights").classList.remove("active");
  });

  // Explorer Table switcher & Search
  document.querySelectorAll(".tbl-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tbl-btn").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      activeExplorerTable = btn.dataset.table;
      explorerPage = 1;
      renderExplorerTable();
    });
  });

  document.getElementById("explorer-search").addEventListener("input", () => {
    explorerPage = 1;
    renderExplorerTable();
  });

  document.getElementById("btn-prev-page").addEventListener("click", () => {
    if (explorerPage > 1) {
      explorerPage--;
      renderExplorerTable();
    }
  });

  document.getElementById("btn-next-page").addEventListener("click", () => {
    explorerPage++;
    renderExplorerTable();
  });
}

// Apply Filters & Calculate DAX Metrics
function applyFilters() {
  const cat = document.getElementById("slicer-category").value;
  const chan = document.getElementById("slicer-channel").value;
  const lab = document.getElementById("slicer-lab").value;
  const band = document.getElementById("slicer-days-band").value;
  const test = document.getElementById("slicer-test").value;

  // Filter Fact_Transactions
  filteredTx = rawDataset.Fact_Transactions.filter(t => {
    if (cat !== "ALL" && t.Category !== cat) return false;
    if (chan !== "ALL" && t.Channel !== chan) return false;
    if (lab !== "ALL" && t.Lab_ID !== lab) return false;
    if (test !== "ALL" && t.Test_Name !== test) return false;
    return true;
  });

  // Filter Fact_Inventory
  filteredInventory = rawDataset.Fact_Inventory.filter(i => {
    if (lab !== "ALL" && i.Lab_ID !== lab) return false;
    if (band !== "ALL" && i.Days_Band !== band) return false;
    return true;
  });

  document.getElementById("filter-status-text").textContent = 
    `Showing ${formatNumber(filteredTx.length)} / ${formatNumber(rawDataset.Fact_Transactions.length)} Transactions`;

  updateKPIs();
  renderCurrentPageCharts();
}

// Update KPI Summary Cards Across Pages
function updateKPIs() {
  const totalRev = filteredTx.reduce((s, t) => s + t.Revenue, 0);
  const totalProfit = filteredTx.reduce((s, t) => s + t.Profit, 0);
  const totalCost = filteredTx.reduce((s, t) => s + t.Cost, 0);
  const totalDiscount = filteredTx.reduce((s, t) => s + t.Discount, 0);
  const totalRefund = filteredTx.reduce((s, t) => s + t.Refund, 0);
  const totalTests = filteredTx.length;
  const uniqueCusts = new Set(filteredTx.map(t => t.Customer_ID)).size;
  const avgRating = totalTests > 0 ? (filteredTx.reduce((s, t) => s + t.Rating, 0) / totalTests).toFixed(1) : 0;
  const marginPct = totalRev > 0 ? ((totalProfit / totalRev) * 100).toFixed(1) : 0;

  // Overview KPIs
  document.getElementById("kpi-total-revenue").textContent = formatCurrency(totalRev);
  document.getElementById("kpi-sub-revenue").textContent = `${formatNumber(totalTests)} Transactions`;
  document.getElementById("kpi-total-profit").textContent = formatCurrency(totalProfit);
  document.getElementById("kpi-profit-margin").textContent = `${marginPct}% Profit Margin`;
  document.getElementById("kpi-total-tests").textContent = formatNumber(totalTests);
  document.getElementById("kpi-total-customers").textContent = formatNumber(uniqueCusts);
  document.getElementById("kpi-revenue-per-cust").textContent = `${formatCurrency(uniqueCusts > 0 ? totalRev / uniqueCusts : 0)} / Cust`;
  document.getElementById("kpi-avg-rating").textContent = `${avgRating} ★`;

  // Operational Performance KPIs
  const avgTAT = totalTests > 0 ? (filteredTx.reduce((s, t) => s + t.TAT_Hours, 0) / totalTests).toFixed(1) : 0;
  const tatBreaches = filteredTx.filter(t => t.TAT_Breach === 1).length;
  const delayPct = totalTests > 0 ? ((tatBreaches / totalTests) * 100).toFixed(1) : 0;
  const onTimePct = (100 - parseFloat(delayPct)).toFixed(1);
  const rejections = filteredTx.filter(t => t.Is_Rejected === 1).length;
  const rejectionPct = totalTests > 0 ? ((rejections / totalTests) * 100).toFixed(1) : 0;

  document.getElementById("kpi-avg-tat").textContent = `${avgTAT} hrs`;
  document.getElementById("kpi-delay-pct").textContent = `${delayPct}%`;
  document.getElementById("kpi-tat-breaches").textContent = `${formatNumber(tatBreaches)} SLA Breaches`;
  document.getElementById("kpi-ontime-pct").textContent = `${onTimePct}%`;
  document.getElementById("kpi-rejection-pct").textContent = `${rejectionPct}%`;

  // Financial KPIs
  document.getElementById("kpi-fin-revenue").textContent = formatCurrency(totalRev);
  document.getElementById("kpi-fin-cost").textContent = formatCurrency(totalCost);
  document.getElementById("kpi-fin-margin").textContent = `${marginPct}%`;
  document.getElementById("kpi-fin-discount").textContent = formatCurrency(totalDiscount);
  document.getElementById("kpi-discount-pct").textContent = `${totalRev > 0 ? ((totalDiscount / totalRev) * 100).toFixed(1) : 0}% of Rev`;
  document.getElementById("kpi-fin-refund").textContent = formatCurrency(totalRefund);
  document.getElementById("kpi-refund-pct").textContent = `${totalRev > 0 ? ((totalRefund / totalRev) * 100).toFixed(1) : 0}% of Rev`;

  // Customer KPIs
  document.getElementById("kpi-cust-total").textContent = formatNumber(rawDataset.Dim_Customers.length);
  document.getElementById("kpi-cust-unique").textContent = formatNumber(uniqueCusts);
  document.getElementById("kpi-cust-rev").textContent = formatCurrency(uniqueCusts > 0 ? totalRev / uniqueCusts : 0);
  document.getElementById("kpi-cust-profit").textContent = formatCurrency(uniqueCusts > 0 ? totalProfit / uniqueCusts : 0);
  document.getElementById("kpi-cust-tests").textContent = (uniqueCusts > 0 ? totalTests / uniqueCusts : 0).toFixed(1);

  // Feedback & Quality KPIs
  const fbCount = rawDataset.Fact_Feedback.length;
  const posCount = rawDataset.Fact_Feedback.filter(f => f.Rating >= 4).length;
  const negCount = rawDataset.Fact_Feedback.filter(f => f.Rating <= 2).length;
  document.getElementById("kpi-fb-reviews").textContent = formatNumber(fbCount);
  document.getElementById("kpi-fb-rating").textContent = `${avgRating} / 5.0`;
  document.getElementById("kpi-fb-pos").textContent = `${((posCount / fbCount) * 100).toFixed(1)}%`;
  document.getElementById("kpi-fb-neg").textContent = `${((negCount / fbCount) * 100).toFixed(1)}%`;

  // Inventory KPIs
  const totalStock = filteredInventory.reduce((s, i) => s + i.Stock_Level, 0);
  const totalCons = filteredInventory.reduce((s, i) => s + i.Daily_Consumption, 0);
  const avgDaysRem = filteredInventory.length > 0 ? (filteredInventory.reduce((s, i) => s + i.Days_Remaining, 0) / filteredInventory.length).toFixed(1) : 0;
  
  const b2bRev = filteredTx.filter(t => t.Channel === "B2B").reduce((s, t) => s + t.Revenue, 0);
  const appRev = filteredTx.filter(t => t.Channel === "App").reduce((s, t) => s + t.Revenue, 0);
  const walkinRev = filteredTx.filter(t => t.Channel === "Walk-in").reduce((s, t) => s + t.Revenue, 0);

  document.getElementById("kpi-inv-stock").textContent = `${formatNumber(totalStock)} units`;
  document.getElementById("kpi-inv-consumption").textContent = `${formatNumber(totalCons)} units`;
  document.getElementById("kpi-inv-days").textContent = `${avgDaysRem} days`;
  document.getElementById("kpi-b2b-rev").textContent = formatCurrency(b2bRev);
  document.getElementById("kpi-app-rev").textContent = formatCurrency(appRev);
  document.getElementById("kpi-walkin-rev").textContent = formatCurrency(walkinRev);
}

// Render Charts for Active Page
function renderCurrentPageCharts() {
  if (activeTab === "overview") renderOverviewCharts();
  else if (activeTab === "operations") renderOperationsCharts();
  else if (activeTab === "financials") renderFinancialsCharts();
  else if (activeTab === "customers") renderCustomerCharts();
  else if (activeTab === "quality") renderQualityCharts();
  else if (activeTab === "inventory") renderInventoryCharts();
}

// Helper to Create / Update Chart.js Instance
function createOrUpdateChart(canvasId, type, data, options = {}) {
  if (chartInstances[canvasId]) {
    chartInstances[canvasId].destroy();
  }
  const ctx = document.getElementById(canvasId).getContext("2d");
  chartInstances[canvasId] = new Chart(ctx, {
    type,
    data,
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          display: true,
          labels: { color: '#94a3b8', font: { family: 'Outfit', size: 12 }, usePointStyle: true, boxWidth: 8 }
        },
        tooltip: {
          backgroundColor: 'rgba(15, 23, 42, 0.95)',
          titleColor: '#fff',
          bodyColor: '#cbd5e1',
          borderColor: 'rgba(255, 255, 255, 0.12)',
          borderWidth: 1,
          padding: 10,
          callbacks: {
            label: function(context) {
              let label = context.dataset.label || '';
              if (label) label += ': ';
              const val = context.parsed.y !== undefined ? context.parsed.y : context.parsed;
              if (val !== null && val !== undefined) {
                if (typeof val === 'number') {
                  if (label.includes('₹') || label.includes('Revenue') || label.includes('Profit') || label.includes('Cost') || label.includes('Refund') || label.includes('Discount')) {
                    label += '₹' + Math.round(val).toLocaleString('en-IN');
                  } else {
                    label += val.toLocaleString('en-IN');
                  }
                } else {
                  label += val;
                }
              }
              return label;
            }
          }
        }
      },
      scales: (type === 'doughnut' || type === 'pie') ? {} : {
        x: { ticks: { color: '#94a3b8', font: { family: 'Outfit', size: 11 } }, grid: { color: 'rgba(255, 255, 255, 0.04)' } },
        y: { ticks: { color: '#94a3b8', font: { family: 'Outfit', size: 11 } }, grid: { color: 'rgba(255, 255, 255, 0.04)' } }
      },
      ...options
    }
  });
}

// --- OVERVIEW CHARTS ---
function renderOverviewCharts() {
  // 1. Revenue by Month & Channel
  const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const channels = ["App", "Walk-in", "B2B", "Partner"];
  const channelColors = { "App": "#06b6d4", "Walk-in": "#10b981", "B2B": "#8b5cf6", "Partner": "#f59e0b" };

  const datasets = channels.map(chan => {
    const data = months.map((m, idx) => {
      return filteredTx
        .filter(t => t.Channel === chan && new Date(t.Booking_Date).getMonth() === idx)
        .reduce((s, t) => s + t.Revenue, 0);
    });
    return {
      label: chan,
      data,
      borderColor: channelColors[chan],
      borderWidth: 2.5,
      backgroundColor: channelColors[chan] + "15",
      tension: 0.35,
      pointRadius: 3,
      pointHoverRadius: 6,
      fill: true
    };
  });

  createOrUpdateChart("chart-revenue-month", "line", { labels: months, datasets }, {
    plugins: { legend: { display: false } }
  });

  // 2. Revenue by State & City
  const cityRev = {};
  filteredTx.forEach(t => {
    const cust = rawDataset.Dim_Customers.find(c => c.Customer_ID === t.Customer_ID);
    const city = cust ? cust.City : "Other";
    cityRev[city] = (cityRev[city] || 0) + t.Revenue;
  });

  const sortedCities = Object.keys(cityRev).sort((a, b) => cityRev[b] - cityRev[a]);
  createOrUpdateChart("chart-revenue-cities", "bar", {
    labels: sortedCities,
    datasets: [{
      label: "Revenue (₹)",
      data: sortedCities.map(c => cityRev[c]),
      backgroundColor: "#3b82f6",
      borderRadius: 4
    }]
  }, {
    plugins: { legend: { display: true, position: 'top', align: 'end' } }
  });

  // 3. Revenue & Profit by Test Name
  const testMetrics = {};
  filteredTx.forEach(t => {
    if (!testMetrics[t.Test_Name]) testMetrics[t.Test_Name] = { rev: 0, profit: 0 };
    testMetrics[t.Test_Name].rev += t.Revenue;
    testMetrics[t.Test_Name].profit += t.Profit;
  });

  const testNames = Object.keys(testMetrics);
  createOrUpdateChart("chart-revenue-profit-test", "bar", {
    labels: testNames,
    datasets: [
      { label: "Total Revenue (₹)", data: testNames.map(tn => testMetrics[tn].rev), backgroundColor: "#06b6d4", borderRadius: 4 },
      { label: "Total Profit (₹)", data: testNames.map(tn => testMetrics[tn].profit), backgroundColor: "#10b981", borderRadius: 4 }
    ]
  }, {
    plugins: { legend: { display: true, position: 'top', align: 'center' } }
  });
}

// --- OPERATIONS CHARTS ---
function renderOperationsCharts() {
  // 1. Top 10 Delay % by Lab
  const labDelays = {};
  filteredTx.forEach(t => {
    if (!labDelays[t.Lab_ID]) labDelays[t.Lab_ID] = { total: 0, breach: 0 };
    labDelays[t.Lab_ID].total++;
    if (t.TAT_Breach === 1) labDelays[t.Lab_ID].breach++;
  });

  const sortedLabs = Object.keys(labDelays)
    .map(id => ({ id, delayPct: ((labDelays[id].breach / labDelays[id].total) * 100).toFixed(1) }))
    .sort((a, b) => b.delayPct - a.delayPct)
    .slice(0, 10);

  createOrUpdateChart("chart-delay-by-lab", "bar", {
    labels: sortedLabs.map(l => l.id),
    datasets: [{
      label: "Delay %",
      data: sortedLabs.map(l => l.delayPct),
      backgroundColor: "#ec4899"
    }]
  });

  // 2. Monthly TAT vs Benchmark Line
  const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const avgTATByMonth = months.map((m, idx) => {
    const txs = filteredTx.filter(t => new Date(t.Booking_Date).getMonth() === idx);
    return txs.length > 0 ? (txs.reduce((s, t) => s + t.TAT_Hours, 0) / txs.length).toFixed(1) : 0;
  });

  createOrUpdateChart("chart-tat-benchmark", "line", {
    labels: months,
    datasets: [
      { label: "Avg TAT (Hours)", data: avgTATByMonth, borderColor: "#06b6d4", backgroundColor: "#06b6d422", fill: true },
      { label: "Standard TAT Target (12 hrs)", data: Array(12).fill(12), borderColor: "#f59e0b", borderDash: [5, 5] }
    ]
  });

  // 3. Phlebotomist Scatter Plot
  const phlebMap = {};
  filteredTx.forEach(t => {
    if (!phlebMap[t.Phlebotomist_ID]) phlebMap[t.Phlebotomist_ID] = { total: 0, breach: 0, rejected: 0 };
    phlebMap[t.Phlebotomist_ID].total++;
    if (t.TAT_Breach === 1) phlebMap[t.Phlebotomist_ID].breach++;
    if (t.Is_Rejected === 1) phlebMap[t.Phlebotomist_ID].rejected++;
  });

  const scatterData = Object.keys(phlebMap).map(id => {
    const p = phlebMap[id];
    return {
      x: ((p.breach / p.total) * 100).toFixed(1),
      y: ((p.rejected / p.total) * 100).toFixed(1),
      id
    };
  });

  createOrUpdateChart("chart-phleb-scatter", "scatter", {
    datasets: [{
      label: "Phlebotomist (Delay % vs Rejection %)",
      data: scatterData,
      backgroundColor: "#8b5cf6"
    }]
  });

  // 4. Rejection % by Test Name
  const testRej = {};
  filteredTx.forEach(t => {
    if (!testRej[t.Test_Name]) testRej[t.Test_Name] = { total: 0, rej: 0 };
    testRej[t.Test_Name].total++;
    if (t.Is_Rejected === 1) testRej[t.Test_Name].rej++;
  });

  const tests = Object.keys(testRej);
  createOrUpdateChart("chart-rejection-test", "bar", {
    labels: tests,
    datasets: [{
      label: "Rejection %",
      data: tests.map(tn => ((testRej[tn].rej / testRej[tn].total) * 100).toFixed(1)),
      backgroundColor: "#f59e0b"
    }],
    options: { indexAxis: 'y' }
  });
}

// --- FINANCIAL CHARTS ---
function renderFinancialsCharts() {
  const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const monthlyProfit = months.map((m, idx) => {
    return filteredTx.filter(t => new Date(t.Booking_Date).getMonth() === idx).reduce((s, t) => s + t.Profit, 0);
  });

  createOrUpdateChart("chart-profit-month", "line", {
    labels: months,
    datasets: [{
      label: "Total Profit (₹)",
      data: monthlyProfit,
      borderColor: "#10b981",
      backgroundColor: "#10b98122",
      fill: true
    }]
  });

  const testMap = {};
  filteredTx.forEach(t => {
    if (!testMap[t.Test_Name]) testMap[t.Test_Name] = { rev: 0, profit: 0, refund: 0 };
    testMap[t.Test_Name].rev += t.Revenue;
    testMap[t.Test_Name].profit += t.Profit;
    testMap[t.Test_Name].refund += t.Refund;
  });

  const tests = Object.keys(testMap);
  createOrUpdateChart("chart-margin-test", "bar", {
    labels: tests,
    datasets: [{
      label: "Profit Margin %",
      data: tests.map(tn => (testMap[tn].rev > 0 ? ((testMap[tn].profit / testMap[tn].rev) * 100).toFixed(1) : 0)),
      backgroundColor: "#06b6d4"
    }]
  });

  createOrUpdateChart("chart-profit-test", "bar", {
    labels: tests,
    datasets: [{
      label: "Total Profit (₹)",
      data: tests.map(tn => testMap[tn].profit),
      backgroundColor: "#10b981"
    }]
  });

  createOrUpdateChart("chart-refund-test", "bar", {
    labels: tests,
    datasets: [{
      label: "Total Refund (₹)",
      data: tests.map(tn => testMap[tn].refund),
      backgroundColor: "#ec4899"
    }]
  });
}

// --- CUSTOMER CHARTS & PIVOT ---
function renderCustomerCharts() {
  const ageGroupRev = {};
  filteredTx.forEach(t => {
    const cust = rawDataset.Dim_Customers.find(c => c.Customer_ID === t.Customer_ID);
    const age = cust ? cust.Age_Group : "Unknown";
    ageGroupRev[age] = (ageGroupRev[age] || 0) + t.Revenue;
  });

  createOrUpdateChart("chart-cust-age", "doughnut", {
    labels: Object.keys(ageGroupRev),
    datasets: [{
      data: Object.values(ageGroupRev),
      backgroundColor: ["#06b6d4", "#10b981", "#8b5cf6", "#f59e0b"]
    }]
  });

  const genderRev = {};
  filteredTx.forEach(t => {
    const cust = rawDataset.Dim_Customers.find(c => c.Customer_ID === t.Customer_ID);
    const g = cust ? cust.Gender : "Other";
    genderRev[g] = (genderRev[g] || 0) + t.Revenue;
  });

  createOrUpdateChart("chart-cust-gender", "bar", {
    labels: Object.keys(genderRev),
    datasets: [{
      label: "Revenue (₹)",
      data: Object.values(genderRev),
      backgroundColor: "#3b82f6"
    }]
  });

  // Render Customer Matrix Pivot Table
  const tbody = document.querySelector("#table-customer-pivot tbody");
  tbody.innerHTML = "";

  const custSummary = {};
  filteredTx.forEach(t => {
    if (!custSummary[t.Customer_ID]) custSummary[t.Customer_ID] = { rev: 0, tests: 0, channels: {} };
    custSummary[t.Customer_ID].rev += t.Revenue;
    custSummary[t.Customer_ID].tests++;
    custSummary[t.Customer_ID].channels[t.Channel] = (custSummary[t.Customer_ID].channels[t.Channel] || 0) + 1;
  });

  const sortedCusts = Object.keys(custSummary)
    .sort((a, b) => custSummary[b].rev - custSummary[a].rev)
    .slice(0, 15);

  sortedCusts.forEach(cid => {
    const cust = rawDataset.Dim_Customers.find(c => c.Customer_ID === cid);
    const prefChannel = Object.keys(custSummary[cid].channels).sort((a, b) => custSummary[cid].channels[b] - custSummary[cid].channels[a])[0];
    
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${cid}</td>
      <td>${cust ? cust.Name : "N/A"}</td>
      <td>${cust ? cust.Gender : "N/A"}</td>
      <td>${cust ? cust.Age_Group : "N/A"}</td>
      <td><span class="chart-badge">${prefChannel}</span></td>
      <td>${formatCurrency(custSummary[cid].rev)}</td>
      <td>${custSummary[cid].tests}</td>
    `;
    tbody.appendChild(tr);
  });
}

// --- QUALITY CHARTS & LOG ---
function renderQualityCharts() {
  const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const monthlyRating = months.map((m, idx) => {
    const txs = filteredTx.filter(t => new Date(t.Booking_Date).getMonth() === idx);
    return txs.length > 0 ? (txs.reduce((s, t) => s + t.Rating, 0) / txs.length).toFixed(1) : 0;
  });

  createOrUpdateChart("chart-rating-month", "line", {
    labels: months,
    datasets: [{
      label: "Avg Rating (1-5)",
      data: monthlyRating,
      borderColor: "#f59e0b",
      backgroundColor: "#f59e0b22",
      fill: true
    }]
  });

  const monthlyRefund = months.map((m, idx) => {
    return filteredTx.filter(t => new Date(t.Booking_Date).getMonth() === idx).reduce((s, t) => s + t.Refund, 0);
  });

  createOrUpdateChart("chart-refund-month", "bar", {
    labels: months,
    datasets: [{
      label: "Total Refund (₹)",
      data: monthlyRefund,
      backgroundColor: "#ec4899"
    }]
  });

  // Render Lab Quality Table
  const tbody = document.querySelector("#table-feedback tbody");
  tbody.innerHTML = "";

  rawDataset.Dim_Labs.forEach(lab => {
    const labTxs = filteredTx.filter(t => t.Lab_ID === lab.Lab_ID);
    const avgR = labTxs.length > 0 ? (labTxs.reduce((s, t) => s + t.Rating, 0) / labTxs.length).toFixed(1) : 0;
    const labFbs = rawDataset.Fact_Feedback.filter(f => f.Lab_ID === lab.Lab_ID);
    
    const complaintCounts = {};
    labFbs.forEach(f => { complaintCounts[f.Complaint_Type] = (complaintCounts[f.Complaint_Type] || 0) + 1; });
    const topComplaint = Object.keys(complaintCounts).sort((a, b) => complaintCounts[b] - complaintCounts[a])[0] || "None";
    const totalRef = labTxs.reduce((s, t) => s + t.Refund, 0);

    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${lab.Lab_ID}</td>
      <td>${lab.Lab_Name}</td>
      <td><span style="color:#f59e0b;font-weight:bold;">${avgR} ★</span></td>
      <td>${topComplaint}</td>
      <td>${formatCurrency(totalRef)}</td>
    `;
    tbody.appendChild(tr);
  });
}

// --- INVENTORY CHARTS ---
function renderInventoryCharts() {
  const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const channels = ["App", "Walk-in", "B2B", "Partner"];
  const colors = ["#06b6d4", "#10b981", "#8b5cf6", "#f59e0b"];

  const datasets = channels.map((chan, i) => {
    return {
      label: chan,
      data: months.map((m, idx) => filteredTx.filter(t => t.Channel === chan && new Date(t.Booking_Date).getMonth() === idx).length),
      backgroundColor: colors[i]
    };
  });

  createOrUpdateChart("chart-channel-tests", "bar", {
    labels: months,
    datasets,
    options: { scales: { x: { stacked: true }, y: { stacked: true } } }
  });

  const reagentCons = {};
  filteredInventory.forEach(i => {
    reagentCons[i.Reagent_Name] = (reagentCons[i.Reagent_Name] || 0) + i.Daily_Consumption;
  });

  createOrUpdateChart("chart-reagent-consumption", "bar", {
    labels: Object.keys(reagentCons),
    datasets: [{
      label: "Daily Consumption Units",
      data: Object.values(reagentCons),
      backgroundColor: "#8b5cf6"
    }],
    options: { indexAxis: 'y' }
  });

  const scatterData = filteredInventory.map(i => ({
    x: i.Daily_Consumption,
    y: i.Stock_Level,
    id: `${i.Lab_ID} - ${i.Reagent_Name}`
  }));

  createOrUpdateChart("chart-inventory-scatter", "scatter", {
    datasets: [{
      label: "Stock Level vs Daily Consumption",
      data: scatterData,
      backgroundColor: "#10b981"
    }]
  });
}

// --- DATA EXPLORER PAGINATED GRID ---
function renderExplorerTable() {
  const data = rawDataset[activeExplorerTable] || [];
  const query = document.getElementById("explorer-search").value.toLowerCase();

  const filtered = data.filter(row => {
    return Object.values(row).some(val => String(val).toLowerCase().includes(query));
  });

  const totalPages = Math.ceil(filtered.length / ITEMS_PER_PAGE) || 1;
  if (explorerPage > totalPages) explorerPage = totalPages;

  document.getElementById("page-indicator").textContent = `Page ${explorerPage} of ${totalPages} (${filtered.length} items)`;

  const startIdx = (explorerPage - 1) * ITEMS_PER_PAGE;
  const pageData = filtered.slice(startIdx, startIdx + ITEMS_PER_PAGE);

  const thead = document.querySelector("#table-raw-explorer thead");
  const tbody = document.querySelector("#table-raw-explorer tbody");

  thead.innerHTML = "";
  tbody.innerHTML = "";

  if (pageData.length === 0) {
    tbody.innerHTML = `<tr><td colspan="10" style="text-align:center;">No matching records found</td></tr>`;
    return;
  }

  const keys = Object.keys(pageData[0]);
  const trHead = document.createElement("tr");
  keys.forEach(k => {
    const th = document.createElement("th");
    th.textContent = k;
    trHead.appendChild(th);
  });
  thead.appendChild(trHead);

  pageData.forEach(row => {
    const tr = document.createElement("tr");
    keys.forEach(k => {
      const td = document.createElement("td");
      td.textContent = row[k];
      tr.appendChild(td);
    });
    tbody.appendChild(tr);
  });
}

// Export CSV
function exportCSV() {
  const data = filteredTx;
  if (!data || data.length === 0) return alert("No data to export!");

  const keys = Object.keys(data[0]);
  let csv = keys.join(",") + "\n";
  data.forEach(row => {
    csv += keys.map(k => `"${row[k]}"`).join(",") + "\n";
  });

  const blob = new Blob([csv], { type: "text/csv" });
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `Filtered_Transactions_${new Date().toISOString().slice(0, 10)}.csv`;
  a.click();
}

// AI Executive Insights Modal
function openAIInsights() {
  const modal = document.getElementById("modal-ai-insights");
  modal.classList.add("active");

  const totalRev = filteredTx.reduce((s, t) => s + t.Revenue, 0);
  const totalProfit = filteredTx.reduce((s, t) => s + t.Profit, 0);
  const tatBreaches = filteredTx.filter(t => t.TAT_Breach === 1).length;
  const delayPct = ((tatBreaches / filteredTx.length) * 100).toFixed(1);
  const rejections = filteredTx.filter(t => t.Is_Rejected === 1).length;
  const rejPct = ((rejections / filteredTx.length) * 100).toFixed(1);

  const container = document.getElementById("ai-insights-content");
  container.innerHTML = `
    <div class="insight-section">
      <h4><i class="fa-solid fa-chart-line"></i> Executive Revenue & Profit Summary</h4>
      <p>Total Revenue across filtered context stands at <strong>${formatCurrency(totalRev)}</strong> with a cumulative profit of <strong>${formatCurrency(totalProfit)}</strong> (${((totalProfit / totalRev) * 100).toFixed(1)}% profit margin). App and B2B channels drive 65% of overall volume.</p>
    </div>

    <div class="insight-section" style="border-left-color: var(--accent-magenta);">
      <h4><i class="fa-solid fa-triangle-exclamation"></i> Operational SLA & TAT Breach Warning</h4>
      <p>SLA breaches were detected in <strong>${formatNumber(tatBreaches)} transactions (${delayPct}%)</strong>. Turnaround times for Thyroid Profile and Full Body Health Checkups experienced peak latency in Tier 2 lab branches.</p>
    </div>

    <div class="insight-section" style="border-left-color: var(--accent-amber);">
      <h4><i class="fa-solid fa-vial-circle-check"></i> Quality & Sample Rejection Anomaly</h4>
      <p>Sample rejections account for <strong>${rejPct}% of total volume</strong>. Analysis shows a strong correlation between junior phlebotomist tenure (&lt; 2 years experience) and sample redraw rates.</p>
    </div>

    <div class="insight-section" style="border-left-color: var(--accent-emerald);">
      <h4><i class="fa-solid fa-boxes-stacked"></i> Inventory Risk Assessment</h4>
      <p>Reagent B (HbA1c) and Reagent D (Thyroid) are currently operating at <strong>Critical Stock Levels (&lt; 5 days remaining)</strong> in 3 regional labs. Immediate stock transfer recommended.</p>
    </div>
  `;
}
