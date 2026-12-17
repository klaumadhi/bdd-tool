package shop;

import io.cucumber.junit.Cucumber;
import io.cucumber.junit.CucumberOptions;
import org.junit.runner.RunWith;

// Lets "mvn -o test" run all scenarios. bdd-tool.py does not use this class: it starts Cucumber directly
// (io.cucumber.core.cli.Main) on one scenario at a time.
@RunWith(Cucumber.class)
@CucumberOptions(features = "src/test/resources/features", glue = "shop.steps", plugin = "summary")
public class RunCucumberTest {
}
